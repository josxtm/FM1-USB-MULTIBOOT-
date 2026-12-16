// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import org.json.JSONArray
import org.json.JSONObject
import java.io.*
import java.security.MessageDigest
import java.time.Instant
import java.util.Locale
import java.util.UUID
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

const val CAPTURE_LIMIT = 16L * 1024 * 1024
const val MAX_TRANSFER = 40L * 1024 * 1024
const val MAX_CHUNK = 4096
@PublishedApi internal const val MAGIC = 0x464D4131

data class Record(val direction: Direction, val nanos: Long, val bytes: ByteArray)

data class SessionMeta(val id: String, val date: String, val declared: String, val transport: String,
                       val source: String, val origin: String = "instrumento", val port: Int = -1) {
    fun json() = JSONObject().put("schema", 1).put("id", id).put("utc", date)
        .put("firmwareDeclared", declared).put("transport", transport).put("descriptor", source)
        .put("origin", origin).put("port", port)
    companion object {
        fun start(declared: String, transport: String, source: String, port: Int) =
            SessionMeta(UUID.randomUUID().toString(), Instant.now().toString(), declared.take(120), transport, source.take(180), port = port)
        fun parse(o: JSONObject): SessionMeta {
            require(o.getInt("schema") == 1)
            return SessionMeta(o.getString("id").take(100), o.getString("utc").take(100),
                o.optString("firmwareDeclared").take(120), o.optString("transport").take(80),
                o.optString("descriptor").take(180), o.optString("origin", "importación").take(80), o.optInt("port", -1))
        }
    }
}

class JournalWriter(file: File, private val limit: Long = CAPTURE_LIMIT) : Closeable {
    private val out = DataOutputStream(BufferedOutputStream(file.outputStream(), 32_768))
    var size = 4L
        private set
    private var last = 0L

    init { out.writeInt(MAGIC) }

    fun append(record: Record): Boolean {
        require(record.bytes.size <= MAX_CHUNK)
        val footprint = record.bytes.size + 11
        if (size + footprint > limit) return false
        val at = record.nanos.coerceAtLeast(last)
        out.writeByte(record.direction.ordinal)
        out.writeLong(at)
        out.writeShort(record.bytes.size)
        out.write(record.bytes)
        if (size / 65_536 != (size + footprint) / 65_536) out.flush()
        size += footprint
        last = at
        return true
    }

    fun flush() = out.flush()
    override fun close() = out.close()
}

object Journal {
    inline fun read(file: File, consume: (Record) -> Unit) {
        require(file.length() in 4..CAPTURE_LIMIT)
        DataInputStream(BufferedInputStream(file.inputStream())).use { input ->
            require(input.readInt() == MAGIC) { "Formato MIDI-RAW no reconocido" }
            var last = 0L
            while (true) {
                val type = input.read()
                if (type < 0) break
                require(type in Direction.entries.indices) { "Dirección no admitida" }
                val time = input.readLong()
                require(time in last..604_800_000_000_000L) { "Tiempo inválido" }
                val count = input.readUnsignedShort()
                require(count <= MAX_CHUNK) { "Fragmento fuera de límite" }
                val bytes = ByteArray(count)
                input.readFully(bytes)
                last = time
                consume(Record(Direction.entries[type], time, bytes))
            }
        }
    }
}

fun sha256(stream: InputStream): String {
    val sha = MessageDigest.getInstance("SHA-256")
    val buffer = ByteArray(32_768)
    var count = stream.read(buffer)
    while (count >= 0) {
        sha.update(buffer, 0, count)
        count = stream.read(buffer)
    }
    return sha.digest().hex().replace(" ", "").lowercase(Locale.ROOT)
}

fun copyBounded(input: InputStream, out: OutputStream, limit: Long): Long {
    val buffer = ByteArray(16_384)
    var total = 0L
    while (true) {
        val n = input.read(buffer)
        if (n < 0) break
        total += n
        require(total <= limit) { "Se superó el límite de ${limit / 1024} KiB" }
        out.write(buffer, 0, n)
    }
    return total
}

fun safeEntry(name: String): Boolean =
    name.length in 1..180 && !name.startsWith('/') && !name.startsWith('\\') &&
        name.none { it == ':' || it == '\\' || it.isISOControl() } &&
        name.trimEnd('/').split('/').all { it.isNotEmpty() && it != "." && it != ".." }

private fun String.html(): String = replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    .replace("\"", "&quot;").replace("'", "&#39;")

object SessionArchive {
    fun report(meta: SessionMeta, analyzer: Analyzer, records: Long, rx: Long, tx: Long, gaps: Long): String = """
        # Sesión FM1 ANALIZER · ${meta.id}

        - Fecha UTC ${meta.date}
        - Origen ${meta.origin}
        - Firmware declarado ${meta.declared.ifBlank { "desconocido" }}
        - Identidad recibida ${analyzer.identity ?: "desconocida"}
        - Transporte ${meta.transport} · puerto ${meta.port.takeIf { it >= 0 } ?: "sin dato"}
        - Descriptor ${meta.source}
        - Registros $records · RX $rx B · TX $tx B · ${analyzer.badMidi} errores de encuadre MIDI
        - Discontinuidades registradas $gaps. Cero eventos de pérdida registrados no certifican ausencia de pérdida física.
        - LCD ${analyzer.lcd.wire?.title ?: "desconocido"} · ${analyzer.lcd.coverage}/57600 píxeles cubiertos · ${analyzer.lcd.patches} bloques
        - Huecos de secuencia ${if (analyzer.lcd.wire == com.josxtm.fm1screen.protocol.Wire.BASE) analyzer.lcd.sequenceMissing else "no medibles"}
        - Telemetría de panel ${if (analyzer.telemetry == null) "sin muestra verificada" else "fm1-base v2 recibido"}

        Las hipótesis correlacionan observaciones. El origen físico requiere evidencia.
    """.trimIndent() + "\n"

    fun export(directory: File, destination: OutputStream, reduced: Boolean, onLcd: ((IntArray) -> ByteArray)? = null,
               frameEncoding: ((IntArray) -> ByteArray)? = onLcd) {
        val raw = directory.resolve("MIDI-RAW.bin")
        val original = boundedObject(directory.resolve("SESSION.json").readText())
        val metadata = SessionMeta.parse(original)
        val termination = original.optString("termination")
        val temp = File.createTempFile("fm1-report-", ".csv", directory)
        val sysex = File.createTempFile("fm1-sysex-", ".jsonl", directory)
        val frames = mutableListOf<Pair<String, ByteArray>>()
        try {
            var records = 0L; var rx = 0L; var tx = 0L; var gaps = 0L
            var eventCount = 0L; var sysCount = 0L
            lateinit var analyzer: Analyzer
            temp.bufferedWriter().use { csv ->
                sysex.bufferedWriter().use { log ->
                    csv.write("direction,relative_ns,transport,port,type,channel,length,fragments,running_status,hex\n")
                    analyzer = Analyzer { event ->
                        eventCount++
                        if (!reduced && temp.length() < 6_000_000) {
                            csv.write("${event.direction},${event.nanos},${metadata.transport.filter(Char::isLetterOrDigit)},${metadata.port},${event.type},${event.channel ?: ""},${event.bytes.size},${event.fragmentCount},${event.running},${event.hex}\n")
                        }
                        if (event.type == MidiType.SYSEX) {
                            sysCount++
                            if (!reduced && sysex.length() < 6_000_000) log.appendLine(JSONObject()
                                .put("direction", event.direction.name).put("nanos", event.nanos)
                                .put("manufacturer", manufacturer(event.bytes)).put("length", event.bytes.size)
                                .put("fragments", event.fragmentCount).put("hex", event.hex).toString())
                        }
                    }
                    var nextPicture = 0L
                    var lastRevision = 0L
                    Journal.read(raw) { record ->
                        records++
                        when (record.direction) {
                            Direction.RX -> rx += record.bytes.size
                            Direction.TX -> tx += record.bytes.size
                            Direction.GAP -> gaps++
                            Direction.MARK -> Unit
                        }
                        analyzer.feed(record)
                        if (!reduced && frameEncoding != null && frames.size < 12 &&
                            analyzer.lcd.coverage == 57_600 && analyzer.lcd.revision != lastRevision && record.nanos >= nextPicture) {
                            frames += "LCD/t-${record.nanos / 1_000_000}.png" to frameEncoding(analyzer.pixels())
                            lastRevision = analyzer.lcd.revision
                            nextPicture = record.nanos + 1_000_000_000L
                        }
                    }
                }
            }
            val content = report(metadata, analyzer, records, rx, tx, gaps) +
                (if (termination.isNotBlank()) "\nFin de registro: ${termination.take(160)}.\n" else "") +
                if (temp.length() >= 6_000_000 || sysex.length() >= 6_000_000) {
                    "\nLas tablas derivadas alcanzaron su límite. MIDI-RAW conserva los fragmentos del registro.\n"
                } else ""
            val hashes = linkedMapOf<String, String>()
            ZipOutputStream(BufferedOutputStream(destination)).use { zip ->
                fun bytes(name: String, content: ByteArray) {
                    zip.putNextEntry(ZipEntry(name))
                    zip.write(content)
                    zip.closeEntry()
                    hashes[name] = sha256(content.inputStream())
                }
                fun file(name: String, value: File) {
                    zip.putNextEntry(ZipEntry(name))
                    value.inputStream().use { it.copyTo(zip) }
                    zip.closeEntry()
                    hashes[name] = value.inputStream().use(::sha256)
                }
                val meta = metadata.json().put("identityReceived", analyzer.identity ?: JSONObject.NULL)
                    .put("rxBytes", rx).put("txBytes", tx).put("discontinuities", gaps)
                    .put("hasRaw", !reduced)
                if (termination.isNotBlank()) meta.put("termination", termination.take(160))
                bytes("SESSION.json", meta.toString(2).toByteArray())
                if (!reduced) {
                    file("MIDI-RAW.bin", raw)
                    if (eventCount > 0) file("MIDI-EVENTS.csv", temp)
                    if (sysCount > 0) file("SYSEX.jsonl", sysex)
                    for (name in listOf("USB-DESCRIPTORS.json", "BLE-INFO.json", "CONTROL-TESTS.json", "FM1-SCREEN-PROFILE.json"))
                        directory.resolve(name).takeIf(File::isFile)?.let { file(name, it) }
                    frames.forEach { (name, png) -> bytes(name, png) }
                    if (frames.isEmpty() && analyzer.lcd.coverage > 0 && onLcd != null)
                        bytes("LCD/parcial.png", onLcd(analyzer.pixels()))
                }
                bytes("COMPATIBILITY.json", JSONObject().put("schema", 1)
                    .put("protocolReceived", analyzer.lcd.wire?.title ?: JSONObject.NULL)
                    .put("coverage", analyzer.lcd.coverage).put("panelReceived", analyzer.telemetry != null)
                    .put("source", metadata.origin).put("limitations", "La sesión no autentica la imagen del firmware.").toString(2).toByteArray())
                bytes("REPORT.md", content.toByteArray())
                bytes("REPORT.html", ("<!doctype html><html lang=\"es\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">" +
                    "<title>FM1 ANALIZER</title><style>body{margin:1.5rem;background:#131c20;color:#dceee9;font:16px system-ui}pre{white-space:pre-wrap}h1{color:#84e8cf}</style>" +
                    "<h1>FM1 ANALIZER</h1><pre>${content.html()}</pre></html>").toByteArray())
                bytes("SHA256SUMS.txt", hashes.entries.joinToString("\n", postfix = "\n") { "${it.value}  ${it.key}" }.toByteArray())
            }
        } finally {
            temp.delete()
            sysex.delete()
        }
    }

    fun import(input: InputStream, sessions: File): File {
        val stage = sessions.resolve(".import-${UUID.randomUUID()}").apply { mkdirs() }
        val keep = setOf("SESSION.json", "MIDI-RAW.bin", "CONTROL-TESTS.json", "USB-DESCRIPTORS.json", "BLE-INFO.json")
        try {
            val hashes = linkedMapOf<String, String>()
            var sums: String? = null
            val seen = mutableSetOf<String>()
            var total = 0L
            ZipInputStream(BufferedInputStream(input)).use { zip ->
                while (true) {
                    val e = zip.nextEntry ?: break
                    require(safeEntry(e.name) && !e.isDirectory && seen.add(e.name) && seen.size <= 48) { "Entrada ZIP insegura" }
                    val limit = minOf(CAPTURE_LIMIT + 32_768, MAX_TRANSFER - total)
                    require(limit >= 0)
                    if (e.name in keep || e.name == "SHA256SUMS.txt") {
                        val bound = if (e.name == "MIDI-RAW.bin") CAPTURE_LIMIT else 262_144L
                        val f = stage.resolve(e.name)
                        total += f.outputStream().use { copyBounded(zip, it, minOf(bound, limit)) }
                        if (e.name == "SHA256SUMS.txt") { sums = f.readText(); f.delete() }
                        else hashes[e.name] = f.inputStream().use(::sha256)
                    } else {
                        val digest = MessageDigest.getInstance("SHA-256")
                        val sink = object : OutputStream() {
                            override fun write(b: Int) { digest.update(b.toByte()) }
                            override fun write(b: ByteArray, off: Int, len: Int) { digest.update(b, off, len) }
                        }
                        total += copyBounded(zip, sink, limit)
                        hashes[e.name] = digest.digest().hex().replace(" ", "").lowercase(Locale.ROOT)
                    }
                }
            }
            val expected = requireNotNull(sums) { "Faltan sumas SHA-256" }.lineSequence().filterNot(String::isBlank)
                .map {
                    val pieces = it.split("  ", limit = 2)
                    require(pieces.size == 2 && pieces[0].matches(Regex("[a-f0-9]{64}")))
                    pieces[1] to pieces[0]
                }.toList()
            require(expected.size == hashes.size && expected.toMap() == hashes) { "El ZIP no supera la verificación de integridad" }
            val original = boundedObject(stage.resolve("SESSION.json").readText())
            val meta = SessionMeta.parse(original)
            Journal.read(stage.resolve("MIDI-RAW.bin")) {}
            val existing = sessions.listFiles().orEmpty().filter { !it.name.startsWith('.') && it.isDirectory }
            require(existing.size < 48 &&
                existing.sumOf { it.resolve("MIDI-RAW.bin").length() } + stage.resolve("MIDI-RAW.bin").length() <= 160L * 1024 * 1024) {
                "Se alcanzó el límite local de almacenamiento de sesiones"
            }
            val target = sessions.resolve(UUID.randomUUID().toString())
            val saved = meta.copy(id = target.name, origin = "reproducción · ${meta.origin}".take(80)).json()
            if (original.has("termination")) saved.put("termination", original.optString("termination").take(160))
            stage.resolve("SESSION.json").writeText(saved.toString())
            require(stage.renameTo(target)) { "No se pudo conservar la sesión" }
            return target
        } finally {
            stage.deleteRecursively()
        }
    }
}

// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import android.graphics.Bitmap
import android.net.Uri
import android.os.Bundle
import android.provider.OpenableColumns
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.*
import kotlinx.coroutines.*
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.InputStream
import java.io.OutputStream

private enum class InputKind { FIRMWARE, CATALOG, SESSION, DOCUMENTARY }
private data class PendingExport(val write: (OutputStream) -> Unit)

class MainActivity : ComponentActivity() {
    internal lateinit var compatibility: com.josxtm.fm1compatibility.CompatibilityStore
    internal lateinit var engine: CaptureEngine
    internal lateinit var transport: Transport
    private lateinit var data: File
    private val work = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)

    internal var catalog by mutableStateOf<List<FirmwareEntry>>(emptyList())
    internal var evidence by mutableStateOf<Map<KnowledgeTopic, List<KnowledgeItem>>>(emptyMap())
    internal var documentary by mutableStateOf<List<DocumentaryReference>>(emptyList())
    internal var declared by mutableStateOf<FirmwareEntry?>(null)
    internal var firmware by mutableStateOf<FirmwareResult?>(null)
    internal var versionComparison by mutableStateOf<String?>(null)
    internal var message by mutableStateOf<String?>(null)
    internal var busy by mutableStateOf(false)
    internal var files by mutableStateOf<List<File>>(emptyList())
    internal var comparison by mutableStateOf<String?>(null)
    internal var reference by mutableStateOf<IntArray?>(null)
    internal var diff by mutableStateOf<String?>(null)
    internal var baselineSession by mutableStateOf<File?>(null)
    internal var selectedSession by mutableStateOf<File?>(null)

    private var chosenInput: InputKind? = null
    private var pending: PendingExport? = null
    private val open = registerForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val kind = chosenInput
        chosenInput = null
        if (kind != null && uri != null) read(kind, uri)
    }
    private val zip = registerForActivityResult(ActivityResultContracts.CreateDocument("application/zip"), ::write)
    private val csv = registerForActivityResult(ActivityResultContracts.CreateDocument("text/csv"), ::write)
    private val image = registerForActivityResult(ActivityResultContracts.CreateDocument("image/png"), ::write)
    private val json = registerForActivityResult(ActivityResultContracts.CreateDocument("application/json"), ::write)
    private val markdown = registerForActivityResult(ActivityResultContracts.CreateDocument("text/markdown"), ::write)
    private val permission = registerForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { results ->
        if (results.values.all { it }) transport.scanBle()
        else message = "Permiso BLE denegado. USB y el análisis offline siguen disponibles."
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        data = filesDir.resolve("sessions").apply { mkdirs() }
        compatibility = com.josxtm.fm1compatibility.CompatibilityStore(this, "ANALIZER")
        engine = CaptureEngine(data)
        transport = Transport(this, engine)
        refreshSessions()
        foregroundTask {
            val bundled = assets.open("catalog.json").bufferedReader().use { Catalog.read(it.readText()) }
            val extra = filesDir.resolve("catalog.json").takeIf(File::isFile)?.let {
                runCatching { Catalog.read(it.readText()) }.getOrDefault(emptyList())
            }.orEmpty()
            val result = Catalog.merge(bundled, extra)
            val references = KnowledgeTopic.entries.associateWith { topic ->
                assets.open(topic.asset).bufferedReader().use { knowledge(topic, it.readText()) }
            }
            val savedDocumentary = android.util.AtomicFile(filesDir.resolve("documentary.json"))
            val restored = runCatching {
                if (savedDocumentary.baseFile.isFile || filesDir.resolve("documentary.json.bak").isFile) {
                    val buffer = ByteArrayOutputStream()
                    savedDocumentary.openRead().use { copyBounded(it, buffer, 2_000_000) }
                    DocumentaryKnowledge.read(buffer.toString(Charsets.UTF_8.name()))
                } else emptyList()
            }
            withContext(Dispatchers.Main) {
                catalog = result
                evidence = references
                documentary = restored.getOrDefault(emptyList())
                if (restored.isFailure) message = "Índice documental local inválido; vuelve a importarlo."
                val choice = getPreferences(MODE_PRIVATE).getString("firmware", "")
                declared = result.firstOrNull { it.id + "/" + it.version == choice }
            }
        }
        setContent { Workbench(this) }
    }

    internal fun choose(row: FirmwareEntry?) {
        declared = row
        getPreferences(MODE_PRIVATE).edit().putString("firmware", row?.let { "${it.id}/${it.version}" }).apply()
    }

    internal fun scan() {
        if (transport.hasBlePermissions()) transport.scanBle() else permission.launch(transport.permissions())
    }
    internal fun selectFirmware() = pick(InputKind.FIRMWARE)
    internal fun selectCatalog() = pick(InputKind.CATALOG)
    internal fun selectDocumentary() = pick(InputKind.DOCUMENTARY)
    internal fun selectArchive() = pick(InputKind.SESSION)

    private fun pick(kind: InputKind) {
        chosenInput = kind
        open.launch(arrayOf("*/*"))
    }

    private fun read(kind: InputKind, uri: Uri) = foregroundTask {
        val display = contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)
            ?.use { if (it.moveToFirst()) it.getString(0) else null } ?: "archivo"
        val input = requireNotNull(contentResolver.openInputStream(uri))
        input.use {
            when (kind) {
                InputKind.FIRMWARE -> {
                    val temp = File.createTempFile("fw-", ".data", cacheDir)
                    try {
                        temp.outputStream().use { out -> copyBounded(input, out, MAX_TRANSFER) }
                        val result = FirmwareInspector.inspect(display, temp)
                        withContext(Dispatchers.Main) {
                            versionComparison = firmware?.let(result::compare)
                            firmware = result
                        }
                    } finally { temp.delete() }
                }
                InputKind.CATALOG -> {
                    val content = ByteArrayOutputStream()
                    copyBounded(input, content, 1_000_000)
                    val result = Catalog.merge(catalog, Catalog.read(content.toString(Charsets.UTF_8.name())))
                    val tmp = filesDir.resolve("catalog.tmp")
                    tmp.writeText(Catalog.json(result))
                    require(tmp.renameTo(filesDir.resolve("catalog.json")))
                    withContext(Dispatchers.Main) {
                        catalog = result
                        message = "${result.size} filas versionadas en el catálogo local."
                    }
                }
                InputKind.DOCUMENTARY -> {
                    val content = ByteArrayOutputStream()
                    copyBounded(input, content, 2_000_000)
                    val raw = content.toString(Charsets.UTF_8.name())
                    val result = DocumentaryKnowledge.read(raw)
                    val target = android.util.AtomicFile(filesDir.resolve("documentary.json"))
                    val stream = target.startWrite()
                    try {
                        stream.write(raw.toByteArray(Charsets.UTF_8))
                        target.finishWrite(stream)
                    } catch (ex: Exception) {
                        target.failWrite(stream)
                        throw ex
                    }
                    withContext(Dispatchers.Main) {
                        documentary = result
                        message = "${result.size} referencias documentales cargadas. Sin autorización TX."
                    }
                }
                InputKind.SESSION -> {
                    require(engine.sessions().size < 48 &&
                        engine.sessions().sumOf { f -> f.resolve("MIDI-RAW.bin").length() } + CAPTURE_LIMIT <= 160L * 1024 * 1024) {
                        "Límite de almacenamiento local. Retira una sesión antes de importar."
                    }
                    val f = OfflineCapture.import(display, input, data)
                    withContext(Dispatchers.Main) {
                        refreshSessions()
                        selectedSession = f
                        message = if (display.endsWith(".zip", true))
                            "Sesión importada con SHA-256 comprobados. Selecciona Reproducir."
                        else "Captura importada. Selecciona Reproducir para examinarla."
                    }
                }
            }
        }
    }

    internal fun replay(f: File) {
        transport.disconnect("Puerto cerrado para reproducción")
        selectedSession = f
        engine.replay(f)
    }

    internal fun delete(f: File) = foregroundTask {
        require(engine.state.value.file != f || !engine.state.value.active && !engine.state.value.replaying)
        require(f.parentFile?.canonicalFile == data.canonicalFile && f.deleteRecursively())
        withContext(Dispatchers.Main) {
            if (selectedSession == f) selectedSession = null
            if (baselineSession == f) baselineSession = null
            refreshSessions()
        }
    }

    internal fun refreshSessions() { files = engine.sessions() }

    internal fun compare(a: File, b: File) = foregroundTask {
        fun summary(dir: File): Analyzer {
            val analyzer = Analyzer()
            Journal.read(dir.resolve("MIDI-RAW.bin"), analyzer::feed)
            return analyzer
        }
        val first = summary(a)
        val second = summary(b)
        val output = buildString {
            appendLine("Sesiones ${a.name.take(8)} → ${b.name.take(8)}")
            appendLine("LCD ${first.lcd.wire?.title ?: "—"} → ${second.lcd.wire?.title ?: "—"}")
            appendLine("Cobertura ${first.lcd.coverage} → ${second.lcd.coverage}")
            appendLine("Bloques ${first.lcd.patches} → ${second.lcd.patches}")
            val keys = first.counts.keys + second.counts.keys
            for (key in keys) appendLine("${key.label} ${first.counts[key] ?: 0} → ${second.counts[key] ?: 0}")
        }
        withContext(Dispatchers.Main) { comparison = output }
    }

    internal fun exportSession(f: File, reduced: Boolean) {
        if (engine.state.value.active && engine.state.value.file == f) {
            message = "Sella la captura antes de exportar esta sesión."
            return
        }
        pending = PendingExport { SessionArchive.export(f, it, reduced, ::pngBytes) }
        zip.launch("FM1-${if (reduced) "INFORME" else "SESION"}-${f.name.take(8)}.zip")
    }

    internal fun exportReport(f: File) {
        if (engine.state.value.active && engine.state.value.file == f) {
            message = "Sella la captura antes de exportar el resumen."
            return
        }
        pending = PendingExport { target ->
            val meta = SessionMeta.parse(JSONObject(f.resolve("SESSION.json").readText()))
            val a = Analyzer()
            var rx = 0L; var tx = 0L; var gaps = 0L; var records = 0L
            Journal.read(f.resolve("MIDI-RAW.bin")) { record ->
                a.feed(record)
                records++
                when (record.direction) {
                    Direction.RX -> rx += record.bytes.size
                    Direction.TX -> tx += record.bytes.size
                    Direction.GAP -> gaps++
                    Direction.MARK -> Unit
                }
            }
            target.write(SessionArchive.report(meta, a, records, rx, tx, gaps).toByteArray())
        }
        markdown.launch("FM1-RESUMEN-${f.name.take(8)}.md")
    }

    internal fun exportCatalog() {
        val value = Catalog.json(catalog)
        pending = PendingExport { it.write(value.toByteArray()) }
        json.launch("FM1-CATALOGO.json")
    }

    internal fun profile(state: CaptureState) {
        val wire = state.lcd.wire ?: return
        if (state.lcd.patches == 0L) return
        val candidate = declared
        val document = screenProfile(candidate, wire, state.identity, state.meta?.origin ?: "observación").toString(2)
        val file = state.file
        pending = PendingExport { out ->
            out.write(document.toByteArray())
            file?.resolve("FM1-SCREEN-PROFILE.json")?.writeText(document)
        }
        json.launch("FM1-SCREEN-PROFILE-experimental.json")
    }

    internal fun exportDiscovery(state: CaptureState) {
        val wire = state.lcd.wire ?: return
        if (state.lcd.patches == 0L) return
        val bytes = discoveryProfile(declared, wire, state.meta, state.lcd, state.identity).toString(2).encodeToByteArray()
        pending = PendingExport { it.write(bytes) }
        json.launch("FM1-DISCOVERY-EVIDENCIA.json")
    }

    internal fun exportEvidenceCsv() {
        val data = knowledgeCsv(evidence[KnowledgeTopic.COMPATIBILITY].orEmpty()).encodeToByteArray()
        pending = PendingExport { it.write(data) }
        csv.launch("FM1-COMPATIBILIDAD.csv")
    }

    internal fun exportPng(pixels: IntArray) {
        pending = PendingExport { it.write(pngBytes(pixels)) }
        image.launch("FM1-LCD-RGB565.png")
    }

    internal fun compareLcd(current: IntArray) {
        val old = reference ?: return
        foregroundTask {
            val pixels = current.indices.count { current[it] != old[it] }
            withContext(Dispatchers.Main) { diff = "$pixels de 57.600 píxeles cambiados. Inferencia visual, no telemetría física." }
        }
    }

    private fun pngBytes(pixels: IntArray): ByteArray {
        val bitmap = Bitmap.createBitmap(pixels, 240, 240, Bitmap.Config.ARGB_8888)
        return try {
            ByteArrayOutputStream().also { check(bitmap.compress(Bitmap.CompressFormat.PNG, 100, it)) }.toByteArray()
        } finally { bitmap.recycle() }
    }

    private fun write(uri: Uri?) {
        val action = pending?.write
        pending = null
        if (action != null && uri != null) foregroundTask {
            requireNotNull(contentResolver.openOutputStream(uri, "wt")).use(action)
            withContext(Dispatchers.Main) { message = "Archivo guardado." }
        }
    }

    private fun foregroundTask(action: suspend () -> Unit) {
        work.launch {
            if (busy) return@launch
            busy = true
            try { withContext(Dispatchers.IO) { action() } }
            catch (ex: CancellationException) { throw ex }
            catch (ex: Exception) { message = ex.localizedMessage ?: "No se pudo completar la operación" }
            finally { busy = false }
        }
    }

    override fun onDestroy() {
        compatibility.close()
        transport.close()
        engine.close()
        work.cancel()
        super.onDestroy()
    }
}

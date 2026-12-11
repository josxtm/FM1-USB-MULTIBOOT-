// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import android.os.SystemClock
import com.josxtm.fm1screen.protocol.Wire
import kotlinx.coroutines.*
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.concurrent.atomic.AtomicBoolean

data class CaptureState(
    val mode: String = "RX ONLY",
    val meta: SessionMeta? = null,
    val active: Boolean = false,
    val replaying: Boolean = false,
    val file: File? = null,
    val totalBytes: Long = 0,
    val txBytes: Long = 0,
    val lostBytes: Long = 0,
    val droppedChunks: Long = 0,
    val events: List<MidiEvent> = emptyList(),
    val counts: Map<MidiType, Long> = emptyMap(),
    val lcd: LcdStatus = LcdStatus(),
    val pixels: IntArray? = null,
    val telemetry: PanelTelemetry? = null,
    val identity: String? = null,
    val malformed: Long = 0,
    val captureMillis: Long = 0,
    val receivedPerSecond: Long = 0,
    val syncsPerSecond: Long = 0,
    val blocksPerSecond: Long = 0,
    val internalMicros: Long? = null,
    val cadenceMillis: Long? = null,
    val eligible: Boolean = false,
    val confirmed: Boolean = false,
    val windowMs: Long = 0,
    val trial: String? = null,
    val trialRemaining: Long = 0,
    val results: List<Trial> = emptyList(),
    val correlations: List<Correlation> = emptyList(),
    val notes: List<String> = emptyList(),
    val discovery: DiscoverySession.Stage = DiscoverySession.Stage.IDLE,
    val notice: String = "Abre un puerto MIDI para registrar una sesión.",
)

internal data class Source(val transport: String, val label: String, val port: Int,
                           val usb: UsbEvidence? = null, val usbJson: String? = null, val bleJson: String? = null)

internal class CaptureEngine(private val directory: File) {
    private sealed interface Op {
        data class Begin(val generation: Long, val meta: SessionMeta, val source: Source,
                         val send: (ByteArray) -> Boolean, val done: CompletableDeferred<Boolean>) : Op
        data class Bytes(val generation: Long, val bytes: ByteArray, val captured: Long,
                         val lostBytes: Long, val lostChunks: Long) : Op
        data class Stop(val reason: String, val generation: Long? = null) : Op
        data class Query(val request: Request) : Op
        data object StartDiscovery : Op
        data object CancelWindow : Op
        data class StartTrial(val step: GuideStep) : Op
        data class Confirm(val description: String) : Op
        data class RestoreGuide(val file: File) : Op
        data class ResetReplay(val file: File, val meta: SessionMeta, val done: CompletableDeferred<Unit>) : Op
        data class ReplayBytes(val record: Record) : Op
        data class ReplayEnd(val message: String) : Op
        data object Tick : Op
        data object Close : Op
    }

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val messages = Channel<Op>(192)
    private val updates = MutableStateFlow(CaptureState())
    val state = updates.asStateFlow()
    private val ingress = Any()
    private var acceptedGeneration = -1L
    private var pendingLostBytes = 0L
    private var pendingLostChunks = 0L
    private var replay: Job? = null
    private val gate = QueryGate()
    private val discovery = DiscoverySession()
    private val txCancelled = AtomicBoolean(false)
    private var meta: SessionMeta? = null
    private var source: Source? = null
    private var current: File? = null
    private var writer: JournalWriter? = null
    private var send: ((ByteArray) -> Boolean)? = null
    private var live = -1L
    private var origin = 0L
    private var timeMs = 0L
    private var lastRelative = 0L
    private var stopAt = 0L
    private var lastTxAt: Long? = null
    private var cadence: Long? = null
    private var rx = 0L
    private var tx = 0L
    private var loss = 0L
    private var lostChunks = 0L
    private var localDelay: Long? = null
    private var notice = "Abre un puerto MIDI para registrar una sesión."
    private val visible = ArrayDeque<MidiEvent>()
    private val notes = ArrayDeque<String>()
    private var analyzer = Analyzer(::event)
    private var bitmapPixels: IntArray? = null
    private var pixelRevision = -1L
    private var clockMs = 0L
    private var lastRx = 0L
    private var lastBlocks = 0L
    private var lastSync = 0L
    private var bytesRate = 0L
    private var blockRate = 0L
    private var syncRate = 0L
    private var isReplay = false
    private var playbackRunning = false
    private val trials = mutableListOf<Trial>()
    private data class Measuring(val step: GuideStep, val start: Long, val end: Long,
                                 val events: MutableMap<String, Int> = linkedMapOf(),
                                 var missing: Boolean = false)
    private var measuring: Measuring? = null

    init {
        directory.mkdirs()
        scope.launch {
            for (op in messages) {
                try {
                    when (op) {
                        is Op.Begin -> begin(op)
                        is Op.Bytes -> if (op.generation == live) {
                            rx += op.bytes.size
                            val at = (op.captured - origin).coerceAtLeast(0)
                            recordLoss(op.lostBytes, op.lostChunks, at)
                            record(Record(Direction.RX, at, op.bytes))
                            localDelay = (SystemClock.elapsedRealtimeNanos() - op.captured).coerceAtLeast(0) / 1_000
                        }
                        is Op.Stop -> if (op.generation == null || op.generation == live) seal(op.reason, op.generation != null)
                        is Op.Query -> {
                            txCancelled.set(false)
                            discovery.reset()
                            command(op.request, true)
                        }
                        Op.StartDiscovery -> {
                            txCancelled.set(false)
                            if (command(Request.INFO, true)) discovery.identifiedQuerySent(SystemClock.elapsedRealtime())
                        }
                        Op.CancelWindow -> { gate.stop(); discovery.cancelled(); notice = "Ventana cerrada. El emisor expira por sí solo." }
                        is Op.StartTrial -> if (writer != null) startTrial(op.step)
                        is Op.Confirm -> confirmLatest(op.description)
                        is Op.RestoreGuide -> restore(op.file)
                        is Op.ResetReplay -> {
                            seal("Puerto cerrado para reproducción", false)
                            reset()
                            current = op.file
                            meta = op.meta
                            isReplay = true
                            playbackRunning = true
                            notice = "Reproducción offline · la salida queda deshabilitada."
                            op.done.complete(Unit)
                        }
                        is Op.ReplayBytes -> if (isReplay) replayRecord(op.record)
                        is Op.ReplayEnd -> if (isReplay) {
                            notice = op.message
                            playbackRunning = false
                        }
                        Op.Tick -> {
                            if (live >= 0) {
                                val now = SystemClock.elapsedRealtime()
                                val elapsed = relative()
                                timeMs = elapsed / 1_000_000
                                val next = discovery.poll(now, gate.recognized, gate.active(now), analyzer.lcd, analyzer.sourceGaps)
                                if (next != null && command(next, true)) discovery.sent(next, now, analyzer.lcd, analyzer.sourceGaps)
                                else if (gate.active(now)) command(Request.RENEW, false)
                                if (measuring?.let { elapsed >= it.end } == true) finishTrial(elapsed)
                            }
                            publish()
                        }
                        Op.Close -> {
                            seal("Aplicación cerrada", false)
                            break
                        }
                    }
                    if (op !is Op.Bytes && op !is Op.ReplayBytes && op !is Op.Tick) publish()
                } catch (ex: Exception) {
                    if (op is Op.Begin) op.done.complete(false)
                    if (op is Op.ResetReplay) op.done.completeExceptionally(ex)
                    runCatching { seal("Error durante la captura", true) }
                    notice = ex.localizedMessage ?: "Error de sesión"
                    publish()
                }
            }
            scope.cancel()
        }
        scope.launch {
            while (isActive) { delay(170); messages.trySend(Op.Tick) }
        }
    }

    suspend fun begin(generation: Long, declared: String, source: Source, tx: (ByteArray) -> Boolean): Boolean {
        replay?.cancelAndJoin()
        val response = CompletableDeferred<Boolean>()
        messages.send(Op.Begin(generation, SessionMeta.start(declared, source.transport, source.label, source.port), source, tx, response))
        return response.await()
    }

    fun receive(generation: Long, buffer: ByteArray, offset: Int, count: Int) = synchronized(ingress) {
        if (generation != acceptedGeneration || count <= 0 || offset < 0 || count > buffer.size - offset) return@synchronized
        val captured = SystemClock.elapsedRealtimeNanos()
        var start = offset
        while (start < offset + count) {
            val end = minOf(start + MAX_CHUNK, offset + count)
            val op = Op.Bytes(generation, buffer.copyOfRange(start, end), captured, pendingLostBytes, pendingLostChunks)
            if (messages.trySend(op).isSuccess) {
                pendingLostBytes = 0
                pendingLostChunks = 0
            } else {
                pendingLostBytes += end - start
                pendingLostChunks++
            }
            start = end
        }
    }

    fun stop(reason: String, generation: Long? = null) {
        synchronized(ingress) {
            if (generation == null || generation == acceptedGeneration) acceptedGeneration = -1
        }
        replay?.cancel()
        post(Op.Stop(reason, generation))
    }
    fun send(command: Request) { if (command != Request.RENEW) post(Op.Query(command)) }
    fun discover() = post(Op.StartDiscovery)
    fun cancelWindow() {
        txCancelled.set(true)
        post(Op.CancelWindow)
    }
    fun guide(step: GuideStep) = post(Op.StartTrial(step))
    fun confirm(value: String) = post(Op.Confirm(value.take(180)))
    fun restoreGuide(file: File) = post(Op.RestoreGuide(file))
    fun close() {
        replay?.cancel()
        synchronized(ingress) { acceptedGeneration = -1 }
        post(Op.Close)
    }
    private fun post(op: Op) { scope.launch { messages.send(op) } }

    fun replay(file: File) {
        val prior = replay
        replay = scope.launch {
            prior?.cancelAndJoin()
            val job = coroutineContext.job
            try {
                val saw = CompletableDeferred<Unit>()
                val m = SessionMeta.parse(boundedObject(file.resolve("SESSION.json").readText()))
                messages.send(Op.ResetReplay(file, m, saw))
                saw.await()
                Journal.read(file.resolve("MIDI-RAW.bin")) { record ->
                    job.ensureActive()
                    messages.send(Op.ReplayBytes(record))
                }
                messages.send(Op.ReplayEnd("Reproducción completa · conserva los tiempos originales."))
            } catch (_: CancellationException) {
                Unit
            } catch (failure: Exception) {
                messages.send(Op.ReplayEnd(failure.localizedMessage ?: "Sesión malformada"))
            }
        }
    }

    fun sessions(): List<File> = directory.listFiles().orEmpty().filter {
        it.isDirectory && !it.name.startsWith('.') && it.resolve("MIDI-RAW.bin").isFile
    }.sortedByDescending { it.lastModified() }.take(48)

    fun selected() = state.value.file

    private fun reset() {
        analyzer = Analyzer(::event)
        visible.clear(); notes.clear()
        rx = 0; tx = 0; loss = 0; lostChunks = 0; timeMs = 0; lastRelative = 0
        pixelRevision = -1; bitmapPixels = null; localDelay = null
        clockMs = 0; lastRx = 0; lastBlocks = 0; lastSync = 0
        bytesRate = 0; blockRate = 0; syncRate = 0; lastTxAt = null; cadence = null
        trials.clear(); measuring = null
        discovery.reset(); txCancelled.set(false)
        source = null; isReplay = false; playbackRunning = false
    }

    private fun begin(op: Op.Begin) {
        seal("Puerto reemplazado", false)
        require(sessions().sumOf { it.resolve("MIDI-RAW.bin").length() } + CAPTURE_LIMIT <= 160L * 1024 * 1024 &&
            sessions().size < 48) { "Límite local de sesiones. Exporta y elimina una sesión para continuar." }
        reset()
        val f = directory.resolve(op.meta.id)
        require(f.mkdir()) { "No se pudo crear la sesión" }
        current = f
        meta = op.meta
        source = op.source
        f.resolve("SESSION.json").writeText(op.meta.json().toString(2))
        op.source.usbJson?.let { f.resolve("USB-DESCRIPTORS.json").writeText(it) }
        op.source.bleJson?.let { f.resolve("BLE-INFO.json").writeText(it) }
        writer = JournalWriter(f.resolve("MIDI-RAW.bin"))
        gate.bind(op.source.usb)
        origin = SystemClock.elapsedRealtimeNanos()
        live = op.generation
        synchronized(ingress) { acceptedGeneration = op.generation }
        send = op.send
        notice = "Registrando RX en almacenamiento local."
        op.done.complete(true)
    }

    private fun relative() = (SystemClock.elapsedRealtimeNanos() - origin).coerceAtLeast(0)

    private fun recordLoss(bytes: Long, chunks: Long, at: Long) {
        if (chunks == 0L) return
        loss += bytes
        lostChunks += chunks
        measuring?.missing = true
        record(Record(Direction.GAP, at, "cola saturada · $chunks fragmentos · $bytes B descartados".toByteArray()))
    }

    private fun record(record: Record) {
        lastRelative = maxOf(lastRelative, record.nanos)
        val normalized = record.copy(nanos = lastRelative)
        val log = writer
        if (log != null && !log.append(normalized)) {
            log.close()
            writer = null
            gate.stop()
            notice = "Límite de 16 MiB. Se selló el archivo y terminó el envío. La escucha en vivo continúa."
            current?.resolve("SESSION.json")?.writeText(meta?.json()?.put("termination", "límite 16 MiB").toString())
            measuring?.missing = true
        }
        analyzer.feed(normalized)
    }

    private fun replayRecord(record: Record) {
        timeMs = record.nanos / 1_000_000
        when (record.direction) {
            Direction.RX -> rx += record.bytes.size
            Direction.TX -> tx += record.bytes.size
            Direction.GAP -> lostChunks++
            Direction.MARK -> {
                if (notes.size == 100) notes.removeFirst()
                notes.addLast(record.bytes.decodeToString().take(800))
            }
        }
        analyzer.feed(record)
    }

    private fun seal(reason: String, discontinuity: Boolean) {
        val (bytes, chunks) = synchronized(ingress) {
            acceptedGeneration = -1L
            (pendingLostBytes to pendingLostChunks).also {
                pendingLostBytes = 0
                pendingLostChunks = 0
            }
        }
        if (live >= 0) {
            recordLoss(bytes, chunks, relative())
            if (discontinuity && writer != null) {
                measuring?.missing = true
                record(Record(Direction.GAP, relative(), reason.toByteArray()))
            }
            if (measuring != null) finishTrial(relative())
        }
        writer?.close()
        writer = null
        send = null
        live = -1
        playbackRunning = false
        gate.bind(null)
        if (discovery.stage != DiscoverySession.Stage.IDLE) discovery.cancelled()
        notice = reason
    }

    private fun command(request: Request, approved: Boolean): Boolean {
        if (live < 0 || writer == null || send == null || txCancelled.get()) return false
        val now = SystemClock.elapsedRealtime()
        val bytes = gate.issue(request, now, approved)
        if (bytes == null) {
            if (approved && discovery.stage == DiscoverySession.Stage.IDLE) notice = "Consulta bloqueada por la identidad, autorización o intervalo."
            return false
        }
        if (txCancelled.get()) return false
        if (send?.invoke(bytes) == true) {
            tx += bytes.size
            val previous = lastTxAt
            if (request == Request.RENEW && previous != null) cadence = now - previous
            lastTxAt = now
            record(Record(Direction.TX, relative(), bytes))
            notice = "TX documentado · ${request.name} · ${bytes.hex()}"
            return true
        } else {
            gate.bind(null)
            discovery.failed()
            notice = "Android no abrió el puerto MIDI de entrada del instrumento. Cierra otros visores."
            record(Record(Direction.MARK, relative(), "Error al abrir/enviar por el puerto MIDI".toByteArray()))
            return false
        }
    }

    private fun event(e: MidiEvent) {
        if (visible.size == 360) visible.removeFirst()
        visible.addLast(e)
        if (e.direction != Direction.RX) return
        if (e.type == MidiType.SYSEX && live >= 0) gate.observe(e.bytes, SystemClock.elapsedRealtime())
        measuring?.let { test ->
            if (e.nanos !in test.start..test.end) return@let
            val kind = when (e.type) {
                MidiType.SYSEX -> "SysEx ${e.bytes.hex(5)}"
                MidiType.CC -> "CC ch${e.channel} #${e.bytes[1].toInt() and 127}"
                MidiType.NOTE_ON, MidiType.NOTE_OFF -> "${e.type.name} ch${e.channel} #${e.bytes[1].toInt() and 127}"
                else -> e.type.name
            }
            if (test.events.size < 96 || kind in test.events) test.events[kind] = (test.events[kind] ?: 0) + 1
        }
    }

    private fun startTrial(step: GuideStep) {
        if (measuring != null) return
        val at = relative()
        measuring = Measuring(step, at, at + step.millis * 1_000_000)
        record(Record(Direction.MARK, at, "INICIO ${step.key} · ${step.instruction}".toByteArray()))
    }

    private fun finishTrial(at: Long) {
        val value = measuring ?: return
        measuring = null
        if (trials.size >= 200) return
        trials += Trial(value.step.key, value.start, minOf(at, value.end),
            IntervalEvidence((minOf(at, value.end) - value.start).coerceAtLeast(0) / 1_000_000,
                value.events.toMap(), value.missing), "")
        saveGuide()
        record(Record(Direction.MARK, at, "FIN ${value.step.key}".toByteArray()))
    }

    private fun confirmLatest(value: String) {
        val prior = trials.removeLastOrNull() ?: return
        trials += prior.copy(confirmation = value)
        saveGuide()
    }

    private fun restore(file: File) {
        if (live < 0 || measuring != null) return
        val value = file.resolve("CONTROL-TESTS.json")
        require(value.length() in 2..262_144) { "Sin pruebas guardadas" }
        val rows = boundedObject(value.readText()).getJSONArray("trials")
        require(rows.length() <= 200)
        trials.clear()
        for (i in 0 until rows.length()) {
            val row = rows.getJSONObject(i)
            val observed = row.getJSONObject("observations")
            val events = observed.keys().asSequence().take(96).associateWith { n -> observed.getInt(n).coerceIn(0, 1_000_000) }
            trials += Trial(row.getString("control"), row.getLong("startNs"), row.getLong("endNs"),
                IntervalEvidence(row.getLong("elapsedMs"), events, row.optBoolean("discontinuous")), row.optString("userConfirmation"))
        }
        record(Record(Direction.MARK, relative(), "Progreso retomado de ${file.name}".toByteArray()))
        saveGuide()
    }

    private fun saveGuide() {
        val target = current ?: return
        target.resolve("CONTROL-TESTS.json").writeText(JSONObject().put("schema", 1)
            .put("trials", JSONArray(trials.map(Trial::json))).toString(2))
    }

    private fun publish() {
        val now = SystemClock.elapsedRealtime()
        val lcd = analyzer.lcd
        if (lcd.revision != pixelRevision) {
            bitmapPixels = if (lcd.patches == 0L) null else analyzer.pixels()
            pixelRevision = lcd.revision
        }
        if (clockMs == 0L) clockMs = now
        if (now - clockMs >= 1000) {
            val dt = now - clockMs
            bytesRate = (rx - lastRx) * 1000 / dt
            blockRate = (lcd.patches - lastBlocks) * 1000 / dt
            syncRate = (lcd.syncs - lastSync) * 1000 / dt
            lastRx = rx; lastBlocks = lcd.patches; lastSync = lcd.syncs; clockMs = now
        }
        val base = trials.lastOrNull { it.key == "baseline" }?.evidence
        val label = trials.lastOrNull()?.key
        val matches = if (base == null || label == "baseline") emptyList()
            else correlate(base, trials.filter { it.key == label }.map(Trial::evidence))
        updates.value = CaptureState(
            if (isReplay) "OFFLINE" else if (gate.active(now)) "TX · VENTANA LIMITADA" else "RX ONLY",
            meta, live >= 0, playbackRunning, current, rx, tx, loss, lostChunks,
            visible.toList().asReversed(), analyzer.counts.toMap(), lcd, bitmapPixels, analyzer.telemetry, analyzer.identity,
            analyzer.badMidi, timeMs, bytesRate, syncRate, blockRate, localDelay, cadence, source?.usb?.atlatlCandidate() == true,
            gate.recognized, gate.remaining(now), measuring?.step?.key,
            measuring?.let { (it.end - relative()).coerceAtLeast(0) / 1_000_000 } ?: 0,
            trials.toList(), matches, notes.toList().asReversed(), discovery.stage, notice,
        )
    }
}

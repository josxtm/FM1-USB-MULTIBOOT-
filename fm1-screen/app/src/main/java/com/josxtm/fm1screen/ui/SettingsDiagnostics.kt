// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.ui

import android.os.PowerManager
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.sp
import com.josxtm.fm1screen.R
import com.josxtm.fm1screen.MainActivity
import com.josxtm.fm1screen.performance.HealthLevel
import com.josxtm.fm1screen.performance.Stage
import com.josxtm.fm1screen.performance.healthLevel
import com.josxtm.fm1screen.protocol.SIDE
import com.josxtm.fm1screen.protocol.Wire
import com.josxtm.fm1screen.transport.MidiCategory
import com.josxtm.fm1screen.transport.StreamState
import com.josxtm.fm1screen.ui.theme.RfmFonts
import com.josxtm.fm1screen.ui.theme.color
import java.util.Locale

@Composable
internal fun DiagnosticsSettings(app: MainActivity) {
    DisposableEffect(app) {
        app.observeDiagnostics(true)
        onDispose { app.observeDiagnostics(false) }
    }
    val stats = app.mirrorStats
    val ports = app.midiPorts
    val latency = app.performanceStages[Stage.INTERNAL_LATEST]
    val cpu = app.androidLoad.normalizedCpuPercent
    val queue = app.queueOccupancy.takeIf { ports.rxOpen }
    Status(when {
        stats.state == StreamState.NO_RESPONSE -> HealthLevel.ERROR
        stats.state in listOf(StreamState.STARTING, StreamState.RECOVERING, StreamState.BLOCKED) -> HealthLevel.WARNING
        ports.rxOpen -> HealthLevel.OK
        else -> HealthLevel.UNKNOWN
    }, stats.state.title)
    Note("RX ${if (ports.rxOpen) screenString(R.string.diag_open) else screenString(R.string.diag_closed)} · TX ${if (ports.txOpen) screenString(R.string.diag_open) else screenString(R.string.diag_closed)}")
    Status(healthLevel(latency?.p95Ms, 20.0, 50.0), "${screenString(R.string.diag_p95)} · ${latency?.p95Ms?.let { "${decimal(it)} ms" } ?: screenString(R.string.diag_no_samples)}")
    Status(healthLevel(cpu, 40.0, 70.0), "${screenString(R.string.diag_cpu)} · ${percent(cpu)}")
    Status(healthLevel(queue, 25.0, 75.0), "${screenString(R.string.diag_rx)} · ${percent(queue)}")

    val remaining = app.analysisRemaining
    if (remaining == null) Action(screenString(R.string.diag_analyze), Glyph.ACTIVITY, enabled = app.canAnalyze, click = app::startAnalysis)
    else {
        Note("${screenString(R.string.diag_observing)} · $remaining s")
        Action(screenString(R.string.diag_cancel), Glyph.CLOSE, click = app::cancelAnalysis)
    }
    app.analysisFinding?.let {
        Caption(it.action)
        Note(it.reason)
    }

    Disclosure(screenString(R.string.diag_communications)) {
        val identity = stats.identity
        val firmware = if (identity.atlatl) "SKIFF Atlatl ${identity.version.orEmpty()}" else identity.reportedName
        Note("${app.link.title} · ${stats.wire?.title ?: screenString(R.string.batch_unconfirmed)}")
        Note("${screenString(R.string.batch_ident)} · ${firmware?.trim() ?: screenString(R.string.batch_unknown)} · ${identity.packageId ?: screenString(R.string.batch_no_package)}")
        app.profile?.let { Note("${screenString(R.string.batch_profile)} · ${it.name} · ${it.version}") }
        app.deviceList.forEach { Note(listOf(it.name, it.details).filter(String::isNotBlank).joinToString(" · ")) }
        Note("RX ${stats.midiMessages} mensajes · ${stats.bytesPerSecond} B/s · ${stats.clockMessages} Clock F8")
        Note("TX ${stats.txMessages} mensajes · ${stats.txBytesPerSecond} B/s · ${stats.requests} solicitudes · ${stats.replies} respuestas")
        stats.lastSysExTx?.let { Note("${screenString(R.string.batch_last_tx)} · " + it.take(160)) }
        stats.lastSysExRx?.let { Note("${screenString(R.string.batch_last_rx)} · " + it.take(160)) }
        app.controlBlocked?.let { Note("${screenString(R.string.batch_blocked)} · $it") }
    }
    Disclosure(screenString(R.string.diag_graphics)) {
        Note("${screenString(R.string.batch_mode)} · ${app.presentation.title}")
        Note("Recibidos ${stats.patchesPerSecond} bloques/s · publicados ${stats.displaysPerSecond}/s · dibujados ${app.rendersPerSecond}/s")
        if (stats.wire == Wire.BIG2) Note("SYNC recibidos · ${stats.syncsPerSecond} fotogramas/s")
        else Note(screenString(R.string.batch_no_frame))
        Note("${stats.blocks} bloques · ${stats.fullFrames} coberturas completas · ${stats.coverage * 100 / (SIDE * SIDE)} % del LCD")
        Note("${app.uiDiscardedFrames} presentaciones omitidas · ${app.transferBytes} B transferidos por regiones")
        Note(stats.sinceGraphicsMs?.let { "Último bloque hace ${it / 1000.0} s" } ?: screenString(R.string.diag_no_graphics))
    }
    Disclosure(screenString(R.string.diag_latency)) {
        Note("Tiempos internos · del callback MIDI al registro de dibujo Android")
        if (app.performanceStages.isEmpty()) Note(screenString(R.string.batch_no_latency))
        app.performanceStages.forEach { (stage, sample) ->
            Note("${stage.title} · P50 ${decimal(sample.p50Ms)} · P95 ${decimal(sample.p95Ms)} · P99 ${decimal(sample.p99Ms)} ms · n=${sample.count}")
        }
        stats.decodingMs?.let { Note("Última decodificación · ${decimal(it)} ms") }
        stats.processingMs?.let { Note("Recepción al framebuffer · ${decimal(it)} ms") }
    }
    Disclosure("Android") {
        val load = app.androidLoad
        Note("CPU por núcleo · ${percent(load.cpuPercent)} · normalizada · ${percent(load.normalizedCpuPercent)}")
        Note("Heap JVM ${load.javaHeapBytes / 1024} KiB · nativo ${load.nativeHeapBytes / 1024} KiB")
        Note("Asignación ${load.allocatedBytesPerSecond?.let { "${it / 1024} KiB/s" } ?: "—"} · GC ${load.gcCount ?: "—"} ciclos / ${load.gcMillis ?: "—"} ms")
        val thermal = app.thermalStatus
        val level = when {
            thermal == null -> HealthLevel.UNKNOWN
            thermal >= PowerManager.THERMAL_STATUS_SEVERE -> HealthLevel.ERROR
            thermal > PowerManager.THERMAL_STATUS_NONE -> HealthLevel.WARNING
            else -> HealthLevel.OK
        }
        val thermalLabel = when (thermal) {
            0 -> screenString(R.string.batch_normal); 1 -> screenString(R.string.batch_light); 2 -> screenString(R.string.batch_moderate); 3 -> screenString(R.string.batch_severe); 4 -> screenString(R.string.batch_critical)
            5 -> screenString(R.string.batch_emergency); 6 -> screenString(R.string.batch_shutdown); else -> screenString(R.string.batch_unavailable)
        }
        Status(level, "${screenString(R.string.batch_thermal)} · $thermalLabel")
    }
    Disclosure(screenString(R.string.diag_buffers)) {
        val depth = app.rxDepth
        Note("RX ${depth.chunks} fragmentos / ${depth.bytes} B · pico ${depth.peakChunks} / ${depth.peakBytes} B")
        Note("${stats.lostBytes} B descartados en la cola · ${stats.discardedPackets} mensajes descartados")
        if (stats.wire == Wire.BASE) Note("${stats.gaps} bloques ausentes según secuencia")
        else Note(screenString(R.string.batch_no_loss))
    }
    Disclosure(screenString(R.string.diag_stability)) {
        Note("${screenString(R.string.batch_duration)} · ${stats.sessionMillis?.let { "${it / 1_000} s" } ?: screenString(R.string.diag_no_session)}")
        Note("Último envío de inicio o renovación · ${stats.sinceRenewalMs?.let { "$it ms" } ?: screenString(R.string.diag_unknown)}")
        Note("Última señal de sesión · ${stats.sinceSessionMs?.let { "$it ms" } ?: screenString(R.string.diag_unknown)}")
        Note("${ports.reconnections} reconexiones · ${stats.manualResync} resincronizaciones manuales · ${stats.retries} reintentos")
        Note("${stats.bad} tramas gráficas SysEx inválidas")
    }
    Disclosure(screenString(R.string.diag_console)) { MidiConsole(app) }
    Disclosure(screenString(R.string.diag_report)) {
        Row(Modifier.fillMaxWidth()) {
            Action(screenString(R.string.diag_export), Glyph.EXPORT, Modifier.weight(1f), click = app::exportLogs)
            Action(screenString(R.string.diag_share), Glyph.LINK, Modifier.weight(1f), click = app::shareLogs)
        }
    }
}

@Composable
private fun percent(value: Double?) = value?.let { "${decimal(it)} %" } ?: screenString(R.string.diag_no_data)
private fun decimal(value: Double) = String.format(Locale.ROOT, "%.2f", value)

@Composable
private fun MidiConsole(app: MainActivity) {
    var filter by rememberSaveable { mutableStateOf<MidiCategory?>(null) }
    var limit by rememberSaveable { mutableStateOf(30) }
    val allLabel = screenString(R.string.diag_all)
    ChoiceMenu(screenString(R.string.diag_filter), filter?.title ?: allLabel, listOf<MidiCategory?>(null) + MidiCategory.entries,
        { it?.title ?: allLabel }) { filter = it; limit = 30 }
    val entries = app.logs.asReversed().filter { filter == null || it.category == filter }
    entries.take(limit).forEach {
        Text(it.line, color = DrawerColors.current.secondary.color, fontFamily = RfmFonts.mono, fontSize = 10.sp)
    }
    if (entries.size > limit) Action(screenString(R.string.diag_more)) { limit += 30 }
}

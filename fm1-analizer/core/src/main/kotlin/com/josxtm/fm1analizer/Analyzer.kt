// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import com.josxtm.fm1screen.protocol.*
import kotlin.math.max

data class Region(val x: Int, val y: Int, val w: Int, val h: Int)
data class LcdStatus(
    val wire: Wire? = null, val coverage: Int = 0, val patches: Long = 0, val syncs: Long = 0,
    val complete: Long = 0, val malformed: Long = 0, val sequenceMissing: Long = 0,
    val lastRegion: Region? = null, val lastMessageBytes: Int = 0, val lastFragments: Int = 0,
    val lastNanos: Long? = null, val revision: Long = 0,
)
data class PanelTelemetry(val buttons: Int, val keys: Int, val encoders: List<Int>, val master: Int,
                          val buttonLeds: Int, val keyLeds: Int, val dimButtons: Int, val dimKeys: Int,
                          val playRed: Boolean)

class Analyzer(private val onEvent: (MidiEvent) -> Unit = {}) {
    private val framebuffer = FrameBuffer()
    private val rx = MidiFramer(Direction.RX, ::event)
    private val tx = MidiFramer(Direction.TX, ::event)
    var lcd = LcdStatus()
        private set
    var telemetry: PanelTelemetry? = null
        private set
    var identity: String? = null
        private set
    var fm1BaseVersion = 0
        private set
    private var priorSequence: Int? = null
    var sourceGaps = 0L
        private set
    val badMidi get() = rx.malformed + tx.malformed
    val counts = mutableMapOf<MidiType, Long>()

    fun feed(record: Record) {
        when (record.direction) {
            Direction.RX -> rx.push(record.nanos, record.bytes)
            Direction.TX -> {
                tx.push(record.nanos, record.bytes)
                if (record.bytes.contentEquals(byteArrayOf(0xF0.toByte(), 0x7D, 0x46, 0x53, 1, 0xF7.toByte()))) beginRefresh()
            }
            Direction.GAP -> {
                rx.reset(); tx.reset()
                sourceGaps++
                priorSequence = null
                framebuffer.forgetCoverage()
                lcd = lcd.copy(coverage = 0)
                telemetry = null
            }
            Direction.MARK -> Unit
        }
    }

    private fun event(e: MidiEvent) {
        counts[e.type] = (counts[e.type] ?: 0) + 1
        onEvent(e)
        if (e.type != MidiType.SYSEX || e.direction != Direction.RX) return
        val bytes = e.bytes
        MirrorPackets.feluccaName(bytes)?.let { identity = it }
        val candidate = MirrorPackets.identify(bytes) ?: return
        val decoded = MirrorPackets.decode(candidate, bytes) ?: return
        if (decoded == MirrorEvent.Invalid) {
            lcd = lcd.copy(malformed = lcd.malformed + 1)
            return
        }
        if (lcd.wire != null && candidate != lcd.wire) return
        when (decoded) {
            is MirrorEvent.Hello -> {
                if (decoded.enabled) {
                    fm1BaseVersion = decoded.version
                    lcd = lcd.copy(wire = candidate)
                } else telemetry = null
            }
            is MirrorEvent.Panel -> if (candidate == Wire.BASE && fm1BaseVersion >= 2) {
                val p = decoded.state
                telemetry = PanelTelemetry(p.heldButtons, p.heldKeys, p.encoderSteps, p.master,
                    p.litButtons, p.litKeys, p.dimButtons, p.dimKeys, p.playRed)
            }
            is MirrorEvent.Pixels -> {
                val seq = decoded.sequence
                if (seq != null && priorSequence == seq) return
                var missing = 0
                if (seq != null) {
                    priorSequence?.let { missing = (seq - it - 1) and 255 }
                    priorSequence = seq
                    if (missing != 0) framebuffer.forgetCoverage()
                }
                val previous = framebuffer.covered
                val changed = framebuffer.apply(decoded.patch)
                val now = framebuffer.covered
                val p = decoded.patch
                lcd = lcd.copy(wire = candidate, coverage = now, patches = lcd.patches + 1,
                    complete = lcd.complete + if (previous != SIDE * SIDE && now == SIDE * SIDE) 1 else 0,
                    sequenceMissing = lcd.sequenceMissing + missing,
                    lastRegion = Region(p.x, p.y, p.width, p.height), lastMessageBytes = bytes.size,
                    lastFragments = e.fragmentCount, lastNanos = e.nanos,
                    revision = lcd.revision + if (changed) 1 else 0)
            }
            MirrorEvent.Sync -> if (lcd.wire == Wire.BIG2) lcd = lcd.copy(syncs = lcd.syncs + 1)
            else -> Unit
        }
    }

    fun beginRefresh() {
        framebuffer.forgetCoverage()
        lcd = lcd.copy(coverage = 0)
    }

    fun pixels() = framebuffer.snapshot()
}

data class SysExComparison(val count: Int, val length: Int, val constants: List<Int>,
                           val variables: List<Int>, val counters: List<Int>, val checksum: String?,
                           val histogram: List<Pair<Int, Int>>)

fun compareSysex(messages: List<ByteArray>): SysExComparison? {
    val selected = messages.takeLast(64).filter { it.size > 3 && it.size == messages.lastOrNull()?.size }
    if (selected.isEmpty()) return null
    val length = selected.first().size
    val constants = (0 until length).filter { i -> selected.all { it[i] == selected[0][i] } }
    val variables = (0 until length).filterNot(constants.toHashSet()::contains)
    val counters = if (selected.size >= 4) variables.filter { i ->
        selected.zipWithNext().all { (a, b) -> ((b[i] - a[i]) and 127) == 1 }
    } else emptyList()
    val checksum = if (selected.size >= 4 && length - 2 in variables && variables.size >= 2 &&
        selected.all { m -> (m.sliceArray(4 until length - 1).sumOf { it.toInt() } and 127) == 0 })
        "Hipótesis · suma módulo 128 desde byte 4" else null
    val histogram = IntArray(256)
    selected.forEach { m -> m.forEach { histogram[it.toInt() and 255]++ } }
    return SysExComparison(selected.size, length, constants, variables, counters, checksum,
        histogram.indices.filter { histogram[it] > 0 }.sortedByDescending { histogram[it] }.take(10).map { it to histogram[it] })
}

data class IntervalEvidence(val elapsedMs: Long, val events: Map<String, Int>, val missing: Boolean = false)
data class Correlation(val signature: String, val rateOverBaseline: Double, val level: String)

fun correlate(base: IntervalEvidence, trials: List<IntervalEvidence>): List<Correlation> {
    if (base.missing || base.elapsedMs <= 0 || trials.any { it.missing } || trials.isEmpty()) return emptyList()
    val signatures = trials.flatMap { it.events.keys }.toSet()
    return signatures.filterNot { it == MidiType.CLOCK.name || it == MidiType.SENSING.name }.mapNotNull { key ->
        val baseRate = (base.events[key] ?: 0) * 1000.0 / base.elapsedMs
        val minTrial = trials.minOf { (it.events[key] ?: 0) * 1000.0 / max(1L, it.elapsedMs) }
        val evidence = minTrial - baseRate
        if (evidence <= 0.15) null else Correlation(key, evidence,
            if (trials.size >= 2) "Inferencia repetida · origen físico sin confirmar" else "Hipótesis · repetir")
    }.sortedByDescending { it.rateOverBaseline }.take(12)
}

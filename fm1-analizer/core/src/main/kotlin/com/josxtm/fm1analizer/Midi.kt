// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

enum class Direction { RX, TX, GAP, MARK }
enum class MidiType(val label: String) {
    NOTE_ON("Note On"), NOTE_OFF("Note Off"), CC("Control Change"), PROGRAM("Program Change"),
    BEND("Pitch Bend"), PRESSURE("Channel Pressure"), POLY("Polyphonic Pressure"),
    CLOCK("MIDI Clock"), START("Start"), STOP("Stop"), CONTINUE("Continue"),
    SENSING("Active Sensing"), COMMON("System Common"), SYSEX("SysEx"), UNKNOWN("Desconocido")
}

data class MidiEvent(val nanos: Long, val direction: Direction, val bytes: ByteArray, val type: MidiType,
                     val fragmentCount: Int = 1, val running: Boolean = false) {
    val channel get() = (bytes[0].toInt() and 255).takeIf { it in 0x80..0xEF }?.let { (it and 15) + 1 }
    val hex get() = bytes.hex()
    val interpretation: String get() {
        fun u(at: Int) = bytes.getOrNull(at)?.toInt()?.and(255) ?: 0
        return when (type) {
            MidiType.NOTE_ON, MidiType.NOTE_OFF -> "Nota ${u(1)} · velocidad ${u(2)}"
            MidiType.CC -> "CC ${u(1)} · valor ${u(2)}"
            MidiType.PROGRAM -> "Programa ${u(1)}"
            MidiType.BEND -> "Bend ${(u(1) or (u(2) shl 7)) - 8192}"
            MidiType.PRESSURE -> "Presión ${u(1)}"
            MidiType.POLY -> "Nota ${u(1)} · presión ${u(2)}"
            MidiType.SYSEX -> "${manufacturer(bytes)} · ${bytes.size} B · $fragmentCount fragmentos"
            else -> type.label
        }
    }
}

private val symbols = "0123456789ABCDEF"
fun ByteArray.hex(limit: Int = size): String = buildString {
    takeLimit@ for (i in 0 until minOf(size, limit)) {
        if (i > 0) append(' ')
        val b = this@hex[i].toInt() and 255
        append(symbols[b shr 4]); append(symbols[b and 15])
    }
}

fun manufacturer(msg: ByteArray): String = when (msg.getOrNull(1)?.toInt()) {
    0 -> if (msg.size >= 5) "ID extendido ${msg.copyOfRange(1, 4).hex()}" else "ID extendido incompleto"
    0x7D -> "ID 7D · desarrollo"
    0x7E -> "Universal no realtime"
    0x7F -> "Universal realtime"
    null -> "Sin ID"
    else -> "ID ${msg.copyOfRange(1, 2).hex()}"
}

/** Byte-stream parser. Realtime bytes never modify a pending short or SysEx message. */
class MidiFramer(private val direction: Direction, private val accept: (MidiEvent) -> Unit) {
    private val sysex = ByteArray(4096)
    private var inSysEx = false
    private var length = 0
    private var fragments = 0
    private var lastChunk = 0L
    private var chunk = 0L
    private var firstAt = 0L
    private var status = 0
    private var running = 0
    private var count = 0
    private var remaining = 0
    private var wasRunning = false
    private val data = ByteArray(2)
    var malformed = 0L
        private set
    var messages = 0L
        private set

    fun reset() {
        if (inSysEx || remaining > 0) malformed++
        inSysEx = false
        length = 0
        status = 0
        running = 0
        remaining = 0
        count = 0
    }

    fun push(nanos: Long, bytes: ByteArray) {
        chunk++
        for (raw in bytes) {
            val b = raw.toInt() and 255
            if (b >= 0xF8) {
                emit(nanos, byteArrayOf(raw))
                continue
            }
            if (inSysEx) {
                if (b == 0xF7 && length < sysex.size) {
                    sysex[length++] = raw
                    if (lastChunk != chunk) fragments++
                    emit(firstAt, sysex.copyOf(length), fragments)
                    inSysEx = false
                    continue
                }
                if (b < 0x80) {
                    if (length < sysex.size - 1) {
                        if (lastChunk != chunk) { fragments++; lastChunk = chunk }
                        sysex[length++] = raw
                    } else { malformed++; inSysEx = false }
                    continue
                }
                malformed++
                inSysEx = false
            }
            if (b >= 0x80) {
                if (remaining > 0) malformed++
                status = 0
                remaining = 0
                count = 0
                if (b == 0xF0) {
                    inSysEx = true
                    length = 1
                    firstAt = nanos
                    fragments = 1
                    lastChunk = chunk
                    sysex[0] = raw
                    running = 0
                } else {
                    if (b in 0x80..0xEF) running = b else running = 0
                    val needed = dataSize(b)
                    if (needed == 0) emit(nanos, byteArrayOf(raw))
                    else begin(b, nanos, false)
                }
            } else {
                if (remaining == 0) {
                    if (running == 0) { malformed++; continue }
                    begin(running, nanos, true)
                }
                data[count++] = raw
                if (--remaining == 0) {
                    val full = ByteArray(count + 1)
                    full[0] = status.toByte()
                    data.copyInto(full, 1, 0, count)
                    emit(firstAt, full, running = wasRunning)
                }
            }
        }
    }

    private fun begin(value: Int, time: Long, reconstructed: Boolean) {
        status = value
        firstAt = time
        count = 0
        remaining = dataSize(value)
        wasRunning = reconstructed
    }

    private fun dataSize(st: Int) = when {
        st in 0xC0..0xDF || st == 0xF1 || st == 0xF3 -> 1
        st in 0x80..0xEF || st == 0xF2 -> 2
        else -> 0
    }

    private fun emit(at: Long, bytes: ByteArray, fragments: Int = 1, running: Boolean = false) {
        val s = bytes[0].toInt() and 255
        val type = if (s < 0xF0) when (s and 0xF0) {
            0x80 -> MidiType.NOTE_OFF
            0x90 -> if (bytes[2] == 0.toByte()) MidiType.NOTE_OFF else MidiType.NOTE_ON
            0xA0 -> MidiType.POLY
            0xB0 -> MidiType.CC
            0xC0 -> MidiType.PROGRAM
            0xD0 -> MidiType.PRESSURE
            0xE0 -> MidiType.BEND
            else -> MidiType.UNKNOWN
        } else when (s) {
            0xF0 -> MidiType.SYSEX
            0xF1, 0xF2, 0xF3, 0xF6 -> MidiType.COMMON
            0xF8 -> MidiType.CLOCK
            0xFA -> MidiType.START
            0xFB -> MidiType.CONTINUE
            0xFC -> MidiType.STOP
            0xFE -> MidiType.SENSING
            else -> MidiType.UNKNOWN
        }
        messages++
        accept(MidiEvent(at, direction, bytes, type, fragments, running))
    }
}

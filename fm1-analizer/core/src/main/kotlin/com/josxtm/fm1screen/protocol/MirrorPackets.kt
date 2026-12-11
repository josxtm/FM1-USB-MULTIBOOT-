// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.protocol

const val SIDE = 240
private const val MAX_SYSEX = 4096

enum class Wire(val title: String) {
    AUTO("Auto"), BASE("fm1-base"), BIG2("Big Screen V2"), BIG1("Big Screen V1")
}

data class Patch(val x: Int, val y: Int, val width: Int, val height: Int, val rgb565: ShortArray)

data class PanelState(
    val heldButtons: Int, val heldKeys: Int, val encoderSteps: List<Int>,
    val master: Int, val litButtons: Int, val litKeys: Int, val playRed: Boolean,
    val dimButtons: Int, val dimKeys: Int,
)

enum class ControlOrigin { DEVICE, LOCAL, DERIVED, UNKNOWN }

fun controlOrigin(deviceHeld: Boolean, localHeld: Boolean, hasTelemetry: Boolean): ControlOrigin = when {
    deviceHeld -> ControlOrigin.DEVICE
    localHeld -> ControlOrigin.LOCAL
    hasTelemetry -> ControlOrigin.DEVICE
    else -> ControlOrigin.UNKNOWN
}

sealed interface MirrorEvent {
    data class Hello(val version: Int, val enabled: Boolean) : MirrorEvent
    data class Pixels(val patch: Patch, val sequence: Int? = null) : MirrorEvent
    data class Panel(val state: PanelState) : MirrorEvent
    data class Ack(val sequence: Int, val operation: Int, val ok: Boolean) : MirrorEvent
    data object PanelIgnored : MirrorEvent
    data object Sync : MirrorEvent
    data object Invalid : MirrorEvent
}

/** Offline observation, not a graphics event, device identity, or a request to act. */
data class BaseV5Diagnostic(
    val opcode: Int, val status: Status, val bodyBytes: Int? = null,
    val midiPacketCount: Int? = null, val chunkOffset: Int? = null, val snapshotBytes: Int? = null,
) {
    enum class Status { ENVELOPE_INVALID, SHAPE_INVALID, METADATA_ONLY }
}

object MirrorPackets {
    private fun ByteArray.u(index: Int) = this[index].toInt() and 255
    private fun ByteArray.le7(index: Int) = u(index) or (u(index + 1) shl 7)
    private fun ByteArray.le16(index: Int) = u(index) or (u(index + 1) shl 8)
    private fun ByteArray.le32(index: Int) = le16(index) or (le16(index + 2) shl 16)

    private fun framed7(message: ByteArray): Boolean =
        message.size in 6..MAX_SYSEX && message.u(0) == 0xF0 &&
            message.u(message.lastIndex) == 0xF7 &&
            (1 until message.lastIndex).none { message.u(it) >= 128 }

    private fun packedBaseOpcode(message: ByteArray): Int? =
        if (message.size >= 10 && message.u(1) == 0 && message.u(2) == 0x32 && (message.u(3) and 3) == 1)
            (message.u(3) ushr 2) or ((message.u(4) and 7) shl 5)
        else null

    fun identify(message: ByteArray): Wire? {
        if (!framed7(message)) return null
        return when {
            message.u(1) == 0x7D && message.u(2) == 0x42 && message.u(3) == 0x53 -> Wire.BIG2
            message.u(1) == 0x7D && message.u(2) == 0x46 && message.u(3) == 0x53 -> Wire.BIG1
            packedBaseOpcode(message)?.let { it in 0x50..0x54 } == true -> Wire.BASE
            else -> null
        }
    }

    /**
     * Optional offline inspection of one already-framed device-to-host message.
     * Does not expose embedded MIDI, hash contents, or snapshot bytes; never reassembles state.
     * Feature decoding and device/transport capability are deliberately unrelated to this result.
     */
    fun inspectBaseV5(message: ByteArray): BaseV5Diagnostic? {
        if (!framed7(message)) return null
        val op = packedBaseOpcode(message)?.takeIf { it in 0x55..0x57 } ?: return null
        val b = baseBody(message)
            ?: return BaseV5Diagnostic(op, BaseV5Diagnostic.Status.ENVELOPE_INVALID)
        val valid = BaseV5Diagnostic.Status.METADATA_ONLY
        val invalid = BaseV5Diagnostic(op, BaseV5Diagnostic.Status.SHAPE_INVALID, b.size)
        return when (op) {
            0x55 -> if (b.size in 4..128 && b.size % 4 == 0 && b.indices.step(4).all { (b.u(it) and 15) >= 2 })
                BaseV5Diagnostic(op, valid, b.size, midiPacketCount = b.size / 4) else invalid
            0x56 -> if (b.size == 4) BaseV5Diagnostic(op, valid, b.size) else invalid
            else -> {
                // S02 caps are those of the pinned upstream, not a negotiation of a new build.
                if (b.size !in 5..972) return invalid
                val offset = b.le16(0)
                val total = b.le16(2)
                if (total !in 1..6144 || offset >= total || b.size - 4 > total - offset) invalid
                else BaseV5Diagnostic(op, valid, b.size, chunkOffset = offset, snapshotBytes = total)
            }
        }
    }

    fun decode(wire: Wire, message: ByteArray): MirrorEvent? {
        if (identify(message) != wire) return null
        return decodeIdentified(wire, message)
    }

    internal fun decodeIdentified(wire: Wire, message: ByteArray, materializePanel: Boolean = true): MirrorEvent? =
        when (wire) {
            Wire.BIG1 -> decodeBig1(message)
            Wire.BIG2 -> decodeBig2(message)
            Wire.BASE -> decodeBase(message, materializePanel)
            Wire.AUTO -> null
        }

    fun feluccaName(message: ByteArray): String? = asciiReply(message, 0x4C, 1, 24)

    fun big1Sound(message: ByteArray): String? = asciiReply(message, 0x53, 2, 40)

    private fun asciiReply(m: ByteArray, family: Int, command: Int, limit: Int): String? {
        if (m.size < 6 || m.u(0) != 0xF0 || m.u(1) != 0x7D || m.u(2) != 0x46 || m.u(3) != family ||
            m.u(4) != command || m.u(m.lastIndex) != 0xF7) return null
        val name = buildString {
            for (i in 5 until minOf(5 + limit, m.lastIndex)) {
                val value = m.u(i)
                if (value == 0) break
                if (value !in 32..126) return null
                append(value.toChar())
            }
        }.trim()
        return name.takeIf { family == 0x53 || it.isNotEmpty() }
    }

    private fun unpackBase(message: ByteArray): ByteArray? {
        val output = ByteArray((message.size - 2) * 7 / 8)
        var bits = 0
        var accumulator = 0
        var index = 0
        for (i in 1 until message.lastIndex) {
            accumulator = accumulator or (message.u(i) shl bits)
            bits += 7
            if (bits >= 8) {
                output[index++] = accumulator.toByte()
                accumulator = accumulator ushr 8
                bits -= 8
            }
        }
        return output.takeIf {
            accumulator == 0 && message.size - 2 == (output.size * 8 + 6) / 7
        }
    }

    private fun rectangle(x: Int, y: Int, w: Int, h: Int) =
        x in 0 until SIDE && y in 0 until SIDE && w in 1..(SIDE - x) && h in 1..(SIDE - y)

    private fun decodeBig1(m: ByteArray): MirrorEvent? {
        if (m.u(4) != 1) return null
        if (m.size !in 14..70 || (m.lastIndex - 9) % 4 != 0) return MirrorEvent.Invalid
        val y = m.le7(5)
        val x = m.le7(7)
        if (!rectangle(x, y, 1, 1)) return MirrorEvent.Invalid
        var width = 0
        for (i in 9 until m.lastIndex step 4) {
            val count = m.u(i)
            if (count == 0 || count > SIDE - x - width || m.u(i + 3) > 3) return MirrorEvent.Invalid
            width += count
        }
        val pixels = ShortArray(width)
        var written = 0
        for (i in 9 until m.lastIndex step 4) {
            val count = m.u(i)
            val color = m.le7(i + 1) or (m.u(i + 3) shl 14)
            pixels.fill(color.toShort(), written, written + count)
            written += count
        }
        return MirrorEvent.Pixels(Patch(x, y, width, 1, pixels))
    }

    private fun decodeBig2(m: ByteArray): MirrorEvent? = when (m.u(4)) {
        1 -> if (m.size == 12 && m.u(5) == 2 && m.le7(6) == SIDE &&
            m.le7(8) == SIDE && m.u(10) == 0) MirrorEvent.Hello(2, true) else MirrorEvent.Invalid
        2 -> {
            if (m.size !in 15..256) MirrorEvent.Invalid
            else {
                val x = m.le7(5)
                val y = m.le7(7)
                val w = m.le7(9)
                val h = m.le7(11)
                if (!rectangle(x, y, w, h)) MirrorEvent.Invalid
                else expand(m, 13, m.lastIndex, w * h, true)?.let {
                    MirrorEvent.Pixels(Patch(x, y, w, h, it))
                } ?: MirrorEvent.Invalid
            }
        }
        3 -> if (m.size == 6) MirrorEvent.Sync else MirrorEvent.Invalid
        else -> null
    }

    private fun baseBody(message: ByteArray): ByteArray? {
        val data = unpackBase(message) ?: return null
        if (data.size < 7 || data.u(0) != 0 || data.u(1) != 0x59) return null
        val size = data.le16(3) or (data.u(5) shl 16)
        if (size != data.size - 7) return null
        val b = data.copyOfRange(6, data.lastIndex)
        return b.takeIf { (it.sumOf { byte -> byte.toInt() and 255 }.inv() and 255) == data.u(data.lastIndex) }
    }

    private fun decodeBase(m: ByteArray, materializePanel: Boolean): MirrorEvent {
        val b = baseBody(m) ?: return MirrorEvent.Invalid
        val size = b.size
        return when (packedBaseOpcode(m)) {
            0x50 -> if (size == 4 && b.u(0) >= 1 && b.u(1) in 0..1 &&
                b.u(2) == SIDE - 1 && b.u(3) == SIDE - 1) MirrorEvent.Hello(b.u(0), b.u(1) == 1)
                else MirrorEvent.Invalid
            0x51, 0x52 -> {
                if (size < 6) return MirrorEvent.Invalid
                val x = b.u(0)
                val y = b.u(1)
                val w = b.u(2)
                val h = b.u(3)
                if (!rectangle(x, y, w, h)) return MirrorEvent.Invalid
                val pixels = if (packedBaseOpcode(m) == 0x51) expand(b, 5, b.size, w * h, false)
                    else if (size == 7) ShortArray(w * h) { ((b.u(5) shl 8) or b.u(6)).toShort() } else null
                if (pixels == null) MirrorEvent.Invalid
                else MirrorEvent.Pixels(Patch(x, y, w, h, pixels), b.u(4))
            }
            0x53 -> if ((size == 21 || size >= 27) && b.le16(13) <= 4096) {
                if (!materializePanel) return MirrorEvent.PanelIgnored
                val lights = b.le16(15)
                MirrorEvent.Panel(PanelState(b.le16(0), b.le32(2), (6..12).map { b[it].toInt() },
                    b.le16(13), lights and 0x7FFF, b.le32(17), lights and 0x8000 != 0,
                    if (size >= 27) b.le16(21) else 0, if (size >= 27) b.le32(23) else 0))
            } else MirrorEvent.Invalid
            0x54 -> if (size == 3 && b.u(2) in 0..1) MirrorEvent.Ack(b.u(0), b.u(1), b.u(2) == 1)
                else MirrorEvent.Invalid
            else -> MirrorEvent.Invalid
        }
    }

    private fun expand(data: ByteArray, start: Int, end: Int, total: Int, big2: Boolean): ShortArray? {
        val result = ShortArray(total)
        val cache = IntArray(64)
        var index = start
        var position = 0
        var color = 0
        while (index < end) {
            val op = data.u(index++)
            val count: Int
            if (big2) {
                count = when {
                    op < 64 -> { color = cache[op]; 1 }
                    op < 96 -> (op and 31) + 1
                    op < 112 && index < end -> (((op and 15) shl 7) or data.u(index++)) + 33
                    op in 112..115 && index + 1 < end -> {
                        color = ((op and 3) shl 14) or (data.u(index++) shl 7) or data.u(index++)
                        val hash = ((color ushr 11) * 3 + ((color ushr 5) and 63) * 5 + (color and 31) * 7) and 63
                        cache[hash] = color
                        1
                    }
                    else -> return null
                }
            } else {
                count = when {
                    op < 128 -> op + 1
                    op < 192 -> { color = cache[op and 63]; 1 }
                    index + 1 < end -> {
                        color = (data.u(index++) shl 8) or data.u(index++)
                        cache[((color * 40503) ushr 10) and 63] = color
                        (op and 63) + 1
                    }
                    else -> return null
                }
            }
            if (count > total - position) return null
            result.fill(color.toShort(), position, position + count)
            position += count
        }
        return result.takeIf { position == total }
    }
}

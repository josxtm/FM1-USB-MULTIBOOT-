// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import com.josxtm.fm1screen.protocol.Wire
import org.junit.Assert.*
import org.junit.Test

internal fun bytes(vararg n: Int) = ByteArray(n.size) { n[it].toByte() }
internal fun row(y: Int, color: Int = 0xf81f) = bytes(
    0xF0, 0x7D, 0x46, 0x53, 1, y and 127, y ushr 7, 0, 0,
    120, color and 127, color ushr 7 and 127, color ushr 14,
    120, color and 127, color ushr 7 and 127, color ushr 14, 0xF7,
)

private fun base(command: Int, body: ByteArray): ByteArray {
    val raw = bytes(0, 0x59, command, body.size, 0, 0) + body +
        bytes(body.sumOf { it.toInt() and 255 }.inv() and 255)
    val output = mutableListOf(0xF0)
    var bits = 0
    var carry = 0
    raw.forEach { b ->
        carry = carry or ((b.toInt() and 255) shl bits)
        bits += 8
        while (bits >= 7) {
            output += carry and 127
            carry = carry ushr 7
            bits -= 7
        }
    }
    if (bits > 0) output += carry
    output += 0xF7
    return output.map(Int::toByte).toByteArray()
}

class ProtocolTest {
    @Test fun fragmentedSysExDoesNotConsumeClock() {
        val messages = mutableListOf<MidiEvent>()
        val f = MidiFramer(Direction.RX, messages::add)
        f.push(100, bytes(0xF0, 0x7D, 0xF8))
        f.push(200, bytes(0x46, 0xF8, 0xF7, 0xF0, 0x01, 0xF7))
        assertEquals(listOf(MidiType.CLOCK, MidiType.CLOCK, MidiType.SYSEX, MidiType.SYSEX), messages.map { it.type })
        assertArrayEquals(bytes(0xF0, 0x7D, 0x46, 0xF7), messages[2].bytes)
        assertEquals(2, messages[2].fragmentCount)
        assertEquals(100L, messages[2].nanos)
    }

    @Test fun decodesChannelStatusWithRunningStatusAndRealtime() {
        val messages = mutableListOf<MidiEvent>()
        val f = MidiFramer(Direction.RX, messages::add)
        f.push(5, bytes(0x91, 40, 127, 41, 0, 0xFA, 0xB0, 20))
        f.push(6, bytes(3, 0xF2, 0x10, 0x01, 62, 0xE4, 5, 6))
        assertEquals(listOf(MidiType.NOTE_ON, MidiType.NOTE_OFF, MidiType.START, MidiType.CC,
            MidiType.COMMON, MidiType.BEND), messages.map { it.type })
        assertEquals(2, messages[1].channel)
        assertTrue(messages[1].running)
        assertTrue(f.malformed > 0)
    }

    @Test fun oversizeAndGapCannotJoinMessageThatCrossesLostBytes() {
        val a = Analyzer()
        a.feed(Record(Direction.RX, 0, bytes(0xF0) + ByteArray(4095)))
        a.feed(Record(Direction.RX, 1, bytes(1, 2, 0xF7)))
        assertTrue(a.badMidi > 0)
        a.feed(Record(Direction.RX, 2, row(0).copyOfRange(0, 8)))
        a.feed(Record(Direction.GAP, 3, bytes()))
        a.feed(Record(Direction.RX, 4, row(0).drop(8).toByteArray()))
        assertEquals(0L, a.lcd.patches)
        assertEquals(1L, a.sourceGaps)
        a.feed(Record(Direction.RX, 5, row(1)))
        assertEquals(240, a.lcd.coverage)
    }

    @Test fun decodesV1FullCoverageAndStrictCoordinates() {
        val a = Analyzer()
        repeat(240) { a.feed(Record(Direction.RX, it.toLong(), row(it))) }
        assertEquals(Wire.BIG1, a.lcd.wire)
        assertEquals(57_600, a.lcd.coverage)
        assertEquals(1L, a.lcd.complete)
        assertEquals(0xffff00ff.toInt(), a.pixels().last())
        val before = a.lcd.revision
        a.feed(Record(Direction.RX, 241, row(1)))
        assertEquals(before, a.lcd.revision)
        a.feed(Record(Direction.RX, 242, row(240)))
        assertEquals(1L, a.lcd.malformed)
        a.feed(Record(Direction.GAP, 244, bytes()))
        assertEquals(0, a.lcd.coverage)
        a.feed(Record(Direction.RX, 245, row(2, 0x07e0)))
        assertEquals(0xff00ff00.toInt(), a.pixels()[480])
    }

    @Test fun decodesV2HelloRgb565AndSync() {
        val a = Analyzer()
        a.feed(Record(Direction.RX, 1, bytes(0xF0, 0x7D, 0x42, 0x53, 1, 2, 112, 1, 112, 1, 0, 0xF7)))
        a.feed(Record(Direction.RX, 2, bytes(0xF0, 0x7D, 0x42, 0x53, 2, 2, 0, 3, 0,
            4, 0, 1, 0, 115, 112, 0, 66, 0xF7)))
        a.feed(Record(Direction.RX, 3, bytes(0xF0, 0x7D, 0x42, 0x53, 3, 0xF7)))
        assertEquals(Wire.BIG2, a.lcd.wire)
        assertEquals(4, a.lcd.coverage)
        assertEquals(1L, a.lcd.syncs)
        assertEquals(0xffff0000.toInt(), a.pixels()[722])
    }

    @Test fun baseTelemetryRequiresItsOwnAnnouncementAndGapsInvalidateCoverage() {
        val a = Analyzer()
        val panel = ByteArray(21).also { it[0] = 2; it[6] = -1; it[15] = 2 }
        a.feed(Record(Direction.RX, 1, base(0x53, panel)))
        assertNull(a.telemetry)
        a.feed(Record(Direction.RX, 2, base(0x50, bytes(2, 1, 239, 239))))
        a.feed(Record(Direction.RX, 3, base(0x53, panel)))
        assertEquals(2, a.telemetry?.buttons)
        assertEquals(-1, a.telemetry?.encoders?.first())
        a.feed(Record(Direction.RX, 4, base(0x52, bytes(0, 0, 4, 2, 1, 0x07, 0xe0))))
        assertEquals(8, a.lcd.coverage)
        a.feed(Record(Direction.RX, 5, base(0x52, bytes(4, 0, 4, 2, 3, 0xf8, 0))))
        assertEquals(8, a.lcd.coverage)
        assertEquals(1L, a.lcd.sequenceMissing)
        a.feed(Record(Direction.GAP, 6, bytes()))
        assertNull(a.telemetry)
    }

    @Test fun onlyExactUsbCandidateAndFreshInfoPermitBoundedQueries() {
        val g = QueryGate()
        val atlatl = UsbEvidence(0x1209, 1, "Felucca", "Hegelton Instruments")
        val reply = bytes(0xF0, 0x7D, 0x46, 0x4C, 1) + "Felucca v1.2.5".toByteArray() + bytes(0xF7)
        g.bind(UsbEvidence(0x1209, 1, "HYP-1 FM-1", "RedtailWorks"))
        assertNull(g.issue(Request.INFO, 0, true))
        g.bind(atlatl)
        assertNull(g.issue(Request.INFO, 0))
        assertNull(g.issue(Request.START, 0, true))
        g.observe(reply, 1)
        assertFalse(g.recognized)
        assertArrayEquals(bytes(0xF0, 0x7D, 0x46, 0x4C, 1, 0xF7), g.issue(Request.INFO, 1, true))
        g.observe(reply, 3_002)
        assertFalse(g.recognized)
        assertNotNull(g.issue(Request.INFO, 5_001, true))
        g.observe(reply, 5_100)
        assertNull(g.issue(Request.START, 6_000))
        assertArrayEquals(bytes(0xF0, 0x7D, 0x46, 0x53, 1, 0xF7), g.issue(Request.START, 6_000, true))
        assertNull(g.issue(Request.RENEW, 6_899))
        assertNotNull(g.issue(Request.RENEW, 6_900))
        assertNull(g.issue(Request.FULL, 7_900))
        assertNotNull(g.issue(Request.FULL, 7_900, true))
        assertNull(g.issue(Request.RENEW, 96_000))
        g.bind(atlatl)
        assertNull(g.issue(Request.START, 97_000, true))
    }

    @Test fun correlationExcludesBackgroundAndRequiresRepeatedChange() {
        val base = IntervalEvidence(1000, mapOf("CLOCK" to 48, "NOTE_ON ch1 #60" to 2))
        val one = IntervalEvidence(1000, mapOf("CLOCK" to 48, "NOTE_ON ch1 #60" to 2, "CC ch1 #10" to 4))
        assertEquals(listOf("CC ch1 #10"), correlate(base, listOf(one)).map { it.signature })
        assertTrue(correlate(base, listOf(one, one)).single().level.startsWith("Inferencia"))
        assertTrue(correlate(base, listOf(one, one.copy(missing = true))).isEmpty())
        assertTrue(correlate(base, listOf(one, base)).isEmpty())
    }

    @Test fun syntheticTenMinuteClockBurstPreservesEveryRow() {
        val a = Analyzer()
        repeat(600) { second ->
            for (y in 0 until 240) {
                val t = second * 1_000_000_000L + y * 4_000_000L
                val r = row(y, second % 2 * 0xF800)
                a.feed(Record(Direction.RX, t, r.copyOf(8) + bytes(0xF8)))
                a.feed(Record(Direction.RX, t + 20, r.drop(8).toByteArray()))
            }
        }
        assertEquals(144_000L, a.lcd.patches)
        assertEquals(144_000L, a.counts[MidiType.CLOCK])
        assertEquals(57_600, a.lcd.coverage)
        assertEquals(0L, a.badMidi)
        assertEquals(0xffff0000.toInt(), a.pixels().last())
    }
}

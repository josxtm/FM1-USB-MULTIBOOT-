// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import com.josxtm.fm1screen.protocol.*
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import java.security.MessageDigest

class SteppaS02Test {
    private fun resource(name: String) = javaClass.getResourceAsStream("/$name")!!.bufferedReader().use { JSONObject(it.readText()) }
    private fun array(a: JSONArray) = (0 until a.length()).map(a::getJSONObject)
    private fun JSONObject.intOrNull(key: String) = if (has(key) && !isNull(key)) getInt(key) else null
    private fun JSONObject.packet() = getString("hex").chunked(2).map { it.toInt(16).toByte() }.toByteArray()
    private val source = resource("steppa-s02-rx-vectors.json")
    private val frames = array(source.getJSONArray("frames")).associateBy { it.getString("id") }

    @Test fun packetVectorsMatchStockGraphicsAndOfflineMetadata() {
        assertEquals(71, frames.size)
        for ((id, vector) in frames) {
            val packet = vector.packet()
            val wire = MirrorPackets.identify(packet)
            assertEquals(id, vector.getString("family"), wire?.name ?: "UNKNOWN")
            val result = wire?.let { MirrorPackets.decode(it, packet) }
            val kind = when (result) {
                null -> "IGNORED"
                MirrorEvent.Invalid -> "INVALID"
                is MirrorEvent.Hello -> {
                    assertEquals(id, vector.getInt("version"), result.version)
                    assertEquals(id, vector.optBoolean("enabled", true), result.enabled)
                    "HELLO"
                }
                is MirrorEvent.Pixels -> {
                    val p = result.patch
                    val r = vector.getJSONArray("region")
                    assertEquals(id, (0 until r.length()).map(r::getInt), listOf(p.x,p.y,p.width,p.height))
                    assertEquals(id, vector.intOrNull("sequence"), result.sequence)
                    assertEquals(id, p.width*p.height, p.rgb565.size)
                    assertTrue(id, p.rgb565.all { (it.toInt() and 65535) == vector.getInt("uniform") })
                    "PIXELS"
                }
                is MirrorEvent.Panel -> "PANEL"
                is MirrorEvent.Ack -> "ACK"
                MirrorEvent.Sync -> "SYNC"
                MirrorEvent.PanelIgnored -> "PANEL_IGNORED"
            }
            assertEquals(id, vector.getString("expect"), kind)
            val actual = MirrorPackets.inspectBaseV5(packet)
            val expected = vector.optJSONObject("v5")
            if (expected == null) {
                assertNull(id, actual)
            } else {
                val d = requireNotNull(actual) { id }
                assertEquals(id, expected.getInt("opcode"), d.opcode)
                assertEquals(id, expected.getString("status"), d.status.name)
                assertEquals(id, expected.intOrNull("bodyBytes"), d.bodyBytes)
                assertEquals(id, expected.intOrNull("midiPacketCount"), d.midiPacketCount)
                assertEquals(id, expected.intOrNull("chunkOffset"), d.chunkOffset)
                assertEquals(id, expected.intOrNull("snapshotBytes"), d.snapshotBytes)
                assertNull(id, wire) // Not eligible for graphics, regardless of structural status.
            }
        }
    }

    private fun framebufferHash(argb: IntArray): String {
        val digest = MessageDigest.getInstance("SHA-256")
        for (c in argb) {
            val rgb565 = ((c ushr 19 and 31) shl 11) or ((c ushr 10 and 63) shl 5) or (c ushr 3 and 31)
            digest.update(rgb565.toByte())
            digest.update((rgb565 ushr 8).toByte())
        }
        return digest.digest().joinToString("") { "%02x".format(it.toInt() and 255) }
    }

    private class RejectTx {
        var attempts = 0
            private set
        var bytes = 0
            private set
        fun accept(e: MidiEvent) {
            if (e.direction != Direction.TX) return
            attempts++
            bytes += e.bytes.size
            error("TX event is forbidden in S02 replay")
        }
    }

    @Test fun coverageOracleAndFramebufferHashesOnPassiveAnalyzer() {
        val sink = RejectTx()
        var an = Analyzer(sink::accept)
        var nanos = 0L
        for (step in array(source.getJSONArray("screenS03Oracle"))) {
            val id = step.getString("id")
            if (step.optBoolean("closeAndNew")) an = Analyzer(sink::accept)
            if (step.has("inputLostBytes")) an.feed(Record(Direction.GAP,++nanos,byteArrayOf()))
            val feed = step.optJSONArray("rx") ?: JSONArray()
            for (i in 0 until feed.length()) an.feed(Record(Direction.RX,++nanos,frames.getValue(feed.getString(i)).packet()))
            assertEquals(id, step.getInt("expectedCurrentCoverage"), an.lcd.coverage)
            assertEquals(id, step.getLong("expectedSequenceMissing"), an.lcd.sequenceMissing)
            if (step.has("expectedCurrentImageComplete")) {
                assertEquals(id,step.getBoolean("expectedCurrentImageComplete"),an.lcd.coverage == 57600)
            }
            if (step.has("expectedFrameRgb565LeSha256")) {
                assertEquals(id,step.getString("expectedFrameRgb565LeSha256"), framebufferHash(an.pixels()))
            }
            if (id == "entry-loss") {
                assertEquals(1L,an.sourceGaps)
                // Visual buffer still contains a previously received pixel; it has no current coverage.
                assertEquals(FrameBuffer.argb(0x001f), an.pixels().last())
            }
        }
        assertEquals(1L,an.lcd.syncs)
        assertEquals(0L,an.lcd.complete)
        assertEquals(source.getInt("expectedTxAttempts"),sink.attempts)
        assertEquals(source.getInt("expectedTxBytes"),sink.bytes)
    }

    @Test fun eachFragmentSplitWithRealtimePreservesPatchAndNoTx() {
        val sink = RejectTx()
        for (id in listOf("base-rle-cache","big1-edge","big2-rect")) {
            val b = frames.getValue(id).packet()
            for (split in 1 until b.size) {
                val an = Analyzer(sink::accept)
                an.feed(Record(Direction.RX,1,b.copyOfRange(0,split)))
                an.feed(Record(Direction.RX,2,byteArrayOf(0xf8.toByte())))
                an.feed(Record(Direction.RX,3,b.copyOfRange(split,b.size)))
                assertEquals("$id : $split",1L,an.lcd.patches)
                assertEquals("$id : $split",2,an.lcd.lastFragments)
                assertEquals(1L,an.counts[MidiType.CLOCK])
            }
        }
        assertEquals(0,sink.attempts)
        assertEquals(0,sink.bytes)
    }

    @Test fun truncatedFragmentCannotCrossLossOrNewSession() {
        val sink = RejectTx()
        val p = frames.getValue("base-fill-all").packet()
        val before = Analyzer(sink::accept)
        before.feed(Record(Direction.RX,1,p.copyOfRange(0,6)))
        before.feed(Record(Direction.GAP,2,byteArrayOf()))
        before.feed(Record(Direction.RX,3,p.copyOfRange(6,p.size)))
        assertEquals(0L,before.lcd.patches)
        assertTrue(before.badMidi > 0)
        val after = Analyzer(sink::accept)
        after.feed(Record(Direction.RX,4,p.copyOfRange(6,p.size)))
        assertEquals(0L,after.lcd.patches)
        after.feed(Record(Direction.RX,5,p))
        assertEquals(1L,after.lcd.patches)
        assertEquals(57600,after.lcd.coverage)
        assertEquals(0,sink.attempts)
        assertEquals(0,sink.bytes)
    }

    @Test fun corruptFrameAndEventMetadataCannotBecomePatchesOrAnotherMidiEvent() {
        val sink = RejectTx()
        val an = Analyzer(sink::accept)
        for ((n,id) in listOf("base-checksum","base-length24","base-padding","state-first","state-last","midi-max","sig-four").withIndex()) {
            an.feed(Record(Direction.RX,n.toLong(),frames.getValue(id).packet()))
        }
        assertEquals(3L,an.lcd.malformed)
        assertEquals(0L,an.lcd.patches)
        assertEquals(0,an.lcd.coverage)
        assertEquals(mapOf(MidiType.SYSEX to 7L),an.counts)
        assertEquals(0,sink.attempts)
        assertEquals(0,sink.bytes)
    }

    @Test fun profileDeclaresNoTxAndDoesNotCertifyFutureOrUnverifiedDevices() {
        val p = resource("fm1-mirror-rx-profile.json")
        assertEquals("fm1-mirror-rx/1",p.getString("schema"))
        assertEquals("RX_ONLY",p.getString("direction"))
        assertEquals("NOT_AUTOMATIC",p.getString("activation"))
        assertEquals(0,p.getInt("maxTxAttempts"))
        assertEquals(0,p.getInt("maxTxBytes"))
        val guards = p.getJSONObject("guardRails")
        assertTrue(guards.keys().asSequence().all { !guards.getBoolean(it) })
        assertTrue(array(p.getJSONArray("unverifiedFirmwareProfiles")).all { it.isNull("graphicWire") && it.isNull("hardwareCapture") })
        val protocols = p.getJSONObject("protocols")
        assertFalse(protocols.getJSONObject("BIG2").getBoolean("syncProvesCompleteCoverage"))
        val base = protocols.getJSONObject("BASE")
        assertEquals("UNVERIFIED_NO_PROMOTION",base.getJSONObject("observedHello").getString("aboveDocumentedRange"))
        assertFalse(base.getJSONObject("eventsV5").getBoolean("reassemble"))
        assertEquals("NO_AUTO_PROFILE_NO_TX",p.getString("unknown"))
        assertEquals(240,p.getJSONObject("geometry").getInt("width"))
        assertEquals(240,p.getJSONObject("geometry").getInt("height"))
        assertEquals(4096,p.getInt("maxSysexBytes"))
        assertNull(MirrorPackets.inspectBaseV5(ByteArray(4097)))
    }
}

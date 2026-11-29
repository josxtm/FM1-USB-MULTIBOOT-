// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import com.josxtm.fm1screen.protocol.Wire
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class DiscoveryTest {
    @get:Rule val files = TemporaryFolder()

    @Test fun distinctTimeoutsAndOnlyOneFullRecovery() {
        val d = DiscoverySession()
        d.identifiedQuerySent(0)
        assertNull(d.poll(3000, false, false, LcdStatus(), 0))
        assertNull(d.poll(3001, false, false, LcdStatus(), 0))
        assertEquals(DiscoverySession.Stage.IDENTITY_TIMEOUT, d.stage)
        d.identifiedQuerySent(5000)
        d.poll(5200, true, false, LcdStatus(), 0)
        assertEquals(Request.START, d.poll(5900, true, false, LcdStatus(), 0))
        d.sent(Request.START, 5900, LcdStatus(), 0)
        val incomplete = LcdStatus(Wire.BIG1, 240, patches = 1)
        assertNull(d.poll(5990, true, true, incomplete, 0))
        assertEquals(DiscoverySession.Stage.PARTIAL, d.stage)
        assertEquals(Request.FULL, d.poll(9900, true, true, incomplete, 0))
        d.sent(Request.FULL, 9900, incomplete, 0)
        assertNull(d.poll(13_900, true, true, incomplete, 0))
        assertEquals(DiscoverySession.Stage.LCD_TIMEOUT, d.stage)
        assertNull(d.poll(14_000, true, true, incomplete, 1))
        assertTrue(d.recoveryUsed)
    }

    @Test fun staticScreenDoesNotTriggerRecoveryButGapDoes() {
        val d = DiscoverySession()
        val complete = LcdStatus(Wire.BIG1, 57_600, 240, complete = 1)
        d.sent(Request.START, 0, LcdStatus(), 0)
        assertNull(d.poll(1000, true, true, complete, 0))
        assertEquals(DiscoverySession.Stage.STREAMING, d.stage)
        assertNull(d.poll(89_500, true, true, complete, 0))
        val damaged = complete.copy(coverage = 0)
        assertEquals(Request.FULL, d.poll(89_600, true, true, damaged, 1))
        d.sent(Request.FULL, 89_600, damaged, 1)
        assertNull(d.poll(89_800, true, true, complete.copy(complete = 2), 1))
        assertEquals(DiscoverySession.Stage.RECOVERED, d.stage)
        assertNull(d.poll(89_850, true, true, complete, 2))
        assertEquals(DiscoverySession.Stage.RECOVERY_LOST, d.stage)
        assertTrue(Finding.RECOVERY_LOST in findings(true, true, false, null, 1, 2, complete, d.stage))
        d.cancelled()
        assertNull(d.poll(89_900, true, false, complete, 2))
    }

    @Test fun movingRenewalAheadOfEmitterTimeoutAvoidsSimulatedExpiry() {
        val gate = QueryGate()
        gate.bind(UsbEvidence(0x1209, 1, "Felucca", "Hegelton Instruments"))
        val info = bytes(0xF0, 0x7D, 0x46, 0x4c, 1) + "FELUCCA V1.2.5".toByteArray() + bytes(0xF7)
        assertNotNull(gate.issue(Request.INFO, 0, true))
        gate.observe(info, 50)
        assertNotNull(gate.issue(Request.START, 900, true))
        var lastReceived = 900L
        for (tick in 1070L..70_000 step 170L) {
            assertTrue("El emisor sintético caducó en $tick", tick - lastReceived <= 3000)
            if (gate.issue(Request.RENEW, tick) != null) lastReceived = tick
        }
        assertTrue(900 + 5000 - 900 > 3000)
        gate.stop()
        assertNull(gate.issue(Request.RENEW, 75_000))
        gate.bind(null)
        assertNull(gate.issue(Request.INFO, 76_000, true))
    }

    @Test fun cancellationInvalidatesPendingIdentityAndRequiresFreshProbe() {
        val gate = QueryGate()
        gate.bind(UsbEvidence(0x1209, 1, "Felucca", "Hegelton Instruments"))
        val info = bytes(0xF0, 0x7D, 0x46, 0x4c, 1) + "FELUCCA V1.2.5".toByteArray() + bytes(0xF7)
        assertNotNull(gate.issue(Request.INFO, 0, true))
        gate.stop()
        gate.observe(info, 100)
        assertFalse(gate.recognized)
        assertNull(gate.issue(Request.START, 1000, true))
        assertNotNull(gate.issue(Request.INFO, 1100, true))
        gate.observe(info, 1200)
        assertTrue(gate.recognized)
        assertNotNull(gate.issue(Request.START, 2000, true))
        gate.stop()
        assertFalse(gate.recognized)
        assertNull(gate.issue(Request.SOUND, 3000, true))
        assertNull(gate.issue(Request.RENEW, 3000))
    }

    @Test fun offlineSysExReconstructsAndScreenLogCannotInventAnImage() {
        val root = files.newFolder()
        val offline = OfflineCapture.import("raw.syx", (row(0) + row(1)).inputStream(), root)
        val a = Analyzer()
        Journal.read(offline.resolve("MIDI-RAW.bin"), a::feed)
        assertEquals(480, a.lcd.coverage)
        assertEquals(0L, a.lcd.lastNanos)
        val sample = "FM1 SCREEN v1.0 · comp. 027\n2026-11-28 [Gráfico] RX Big Screen V1 · 18 B · ${row(10).hex()}"
        val screen = OfflineCapture.import("FM1-SCREEN-diagnostico.txt", sample.byteInputStream(), root)
        var marks = 0
        val screenAnalysis = Analyzer()
        Journal.read(screen.resolve("MIDI-RAW.bin")) { r -> if (r.direction == Direction.MARK) marks++; screenAnalysis.feed(r) }
        assertEquals(2, marks)
        assertNull(screenAnalysis.lcd.wire)
        assertThrows(IllegalArgumentException::class.java) {
            OfflineCapture.import("other.txt", "intento".byteInputStream(), root)
        }
    }

    @Test fun offlineJsonPreservesProvidedTimestampAndDirection() {
        val root = files.newFolder()
        val json = """{"schema":1,"events":[{"direction":"RX","nanos":30,"hex":"90 30 20"},{"direction":"TX","nanos":50,"hex":"F0 7D F7"}]}"""
        val found = arrayListOf<Record>()
        val file = OfflineCapture.import("data.json", json.byteInputStream(), root)
        Journal.read(file.resolve("MIDI-RAW.bin"), found::add)
        assertEquals(listOf(30L, 50L), found.map { it.nanos })
        assertEquals(Direction.TX, found[1].direction)
        assertThrows(IllegalArgumentException::class.java) {
            OfflineCapture.import("data.json", json.replace("50", "10").byteInputStream(), root)
        }
    }

    @Test fun missingResponseStaysAQualificationOfEvidence() {
        val passive = findings(true, true, false, null, 0, 0, LcdStatus(), DiscoverySession.Stage.IDLE)
        assertTrue(Finding.UNSOLICITED in passive)
        assertFalse(Finding.TRANSPORT_MISSING in passive)
        val after = findings(true, true, false, null, 5, 0, LcdStatus(), DiscoverySession.Stage.IDENTITY_TIMEOUT)
        assertTrue(Finding.IDENTITY_TIMEOUT in after)
        assertTrue(Finding.UNKNOWN_MESSAGES in after)
    }

    @Test fun firmwarePackageIdentityCannotBecomeAnActiveProfile() {
        val n = "FM-1_742125"
        val block = ByteArray(960)
        repeat(20) { i -> block[48 * i + 47] = (n.getOrNull(i)?.let { it.code + i + 1 } ?: 125).toByte() }
        val sample = files.newFile().apply { writeBytes(block) }
        val fw = FirmwareInspector.inspect("atlatl.fwsc", sample)
        assertEquals(n, fw.packageIdentity)
        val m = SessionMeta.start("Atlatl", "USB MIDI", "Felucca", 0).copy(origin = "fixture sintético")
        val record = discoveryProfile(null, Wire.BIG1, m, LcdStatus(Wire.BIG1, 240, patches = 1), "FELUCCA V1.2.5")
        assertFalse(record.getBoolean("allowsTx"))
        assertTrue(record.isNull("policyReference"))
        assertEquals("P01", record.getString("protocol"))
        assertFalse(record.has("commandBytes"))
    }

    @Test fun knowledgeCsvEscapesFormulaAndFields() {
        val raw = """{"schema":1,"firmwares":[{"name":"=A1","scope":"USB","status":"SIMULADO","detail":"a,b"}]}"""
        val entries = knowledge(KnowledgeTopic.COMPATIBILITY, raw)
        assertEquals("SIMULADO", entries.single().status)
        val csv = knowledgeCsv(entries)
        assertTrue(csv.contains("\"'=A1\""))
        assertTrue(csv.contains("\"a,b\""))
    }
}

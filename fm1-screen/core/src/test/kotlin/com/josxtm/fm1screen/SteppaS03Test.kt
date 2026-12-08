// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen

import com.josxtm.fm1screen.performance.PresentationMode
import com.josxtm.fm1screen.protocol.*
import com.josxtm.fm1screen.transport.*
import java.security.MessageDigest
import java.util.concurrent.TimeUnit
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test

class SteppaS03Test {
    private val source = javaClass.getResourceAsStream("/steppa-s02-rx-vectors.json")!!
        .bufferedReader().use { JSONObject(it.readText()) }
    private fun array(a: JSONArray) = (0 until a.length()).map(a::getJSONObject)
    private val frames = array(source.getJSONArray("frames")).associate {
        it.getString("id") to it.getString("hex").chunked(2).map { b -> b.toInt(16).toByte() }.toByteArray()
    }

    @Test fun exactS02CoverageAndAllRgb565Pixels() {
        val rig = Rig()
        for (step in array(source.getJSONArray("screenS03Oracle"))) {
            val id = step.getString("id")
            if (step.optBoolean("closeAndNew")) rig.reconnect()
            if (step.has("inputLostBytes")) rig.session.inputLost(step.getLong("inputLostBytes"))
            val rx = step.optJSONArray("rx") ?: JSONArray()
            for (i in 0 until rx.length()) rig.offer(frames.getValue(rx.getString(i)))
            rig.advance()
            assertEquals(id, step.getInt("expectedCurrentCoverage"), rig.stats.coverage)
            assertEquals(id, step.getInt("expectedSequenceMissing"), rig.stats.gaps)
            if (step.has("expectedCurrentImageComplete")) {
                assertEquals(id,step.getBoolean("expectedCurrentImageComplete"),rig.stats.coverage == 57600)
            }
            if (step.has("expectedFrameRgb565LeSha256")) {
                assertEquals(id, step.getString("expectedFrameRgb565LeSha256"), hash(rig.display))
            }
            when (id) {
                "base-sequence-gap", "entry-loss" -> {
                    assertTrue(rig.stats.retainedImageMayBeStale)
                    assertEquals(0x001f.toShort(),rig.display.last())
                }
                "base-full-rx-recovery", "physical-disconnect-model", "big2-partial-sync" ->
                    assertFalse(rig.stats.retainedImageMayBeStale)
            }
        }
        assertEquals(0L,rig.stats.fullFrames)
        assertEquals(0,rig.txAttempts)
        assertEquals(0,rig.txBytes)
    }

    @Test fun eachS02FragmentBoundaryAndClockPreservesRegionPixels() {
        var splits = 0
        val expect = mapOf("base-rle-cache" to Pair(4*240+3,0x801f),
            "big1-edge" to Pair(239*240+238,0xf81f), "big2-rect" to Pair(239*240+238,0xf81f))
        for ((id, wanted) in expect) {
            val wire = frames.getValue(id)
            for (i in 1 until wire.size) {
                val r = Rig()
                r.offer(wire.copyOfRange(0,i))
                r.offer(byteArrayOf(0xf8.toByte()))
                r.offer(wire.copyOfRange(i,wire.size))
                r.advance()
                assertEquals(id,1L,r.stats.blocks)
                assertEquals(1L,r.stats.clockMessages)
                assertEquals(wanted.second.toShort(),r.display[wanted.first])
                assertEquals(0,r.txAttempts)
                assertEquals(0,r.txBytes)
                splits++
            }
        }
        assertEquals(51,splits)
    }

    @Test fun overflowDiscardsFragmentsBeforeNextValidFrameAndNoTxOnPassiveRecovery() {
        val r = Rig(MidiIngress(maxBytes = 64,maxChunks = 4))
        r.offer(frames.getValue("base-fill-all"))
        r.advance()
        val p = frames.getValue("base-fill-blue")
        r.offer(p.copyOfRange(0,6))
        r.drain()
        r.offer(ByteArray(65))
        r.offer(p.copyOfRange(6,p.size))
        r.advance()
        assertEquals(1L,r.stats.blocks)
        assertEquals(65L,r.stats.lostBytes)
        assertEquals(0,r.stats.coverage)
        assertTrue(r.stats.retainedImageMayBeStale)
        assertEquals(0xf81f.toShort(),r.display.last())
        r.session.requestRefresh()
        r.session.key(0,true)
        r.session.clearControls()
        r.advance()
        r.offer(p)
        r.advance()
        assertEquals(1,r.stats.coverage)
        assertEquals(0,r.txAttempts)
        assertEquals(0,r.txBytes)
    }

    @Test fun corruptFrameAndHelloDisabledNeverRetainAFalseClaimOfFullCoverage() {
        val r = Rig()
        r.offer(frames.getValue("base-hello-5"))
        r.offer(frames.getValue("base-fill-all"))
        r.advance()
        r.offer(frames.getValue("base-checksum"))
        r.advance()
        assertEquals(1,r.stats.bad)
        assertEquals(0,r.stats.coverage)
        assertTrue(r.stats.retainedImageMayBeStale)
        r.offer(frames.getValue("base-fresh-all"))
        r.advance()
        assertEquals(57600,r.stats.coverage)
        r.offer(frames.getValue("base-hello-off"))
        r.advance()
        assertEquals(0,r.stats.coverage)
        assertTrue(r.stats.retainedImageMayBeStale)
        assertEquals(0,r.txAttempts)
        assertEquals(0,r.txBytes)
    }

    @Test fun thirtyMinuteTrafficModelFast() = endurance(false)

    @Test fun thirtyMinuteWallClockRx() {
        assumeTrue("Set FM1_S03_WALL_CLOCK=1 for the 30-minute passive replay",System.getenv("FM1_S03_WALL_CLOCK") == "1")
        endurance(true)
    }

    private fun endurance(wall: Boolean) {
        val r = Rig()
        val expected = ShortArray(57600)
        var lost = 0
        var reconnect = 0
        var rgbChecks = 0
        var peakBytes = 0
        var peakChunks = 0
        var maxOverrun = 0L
        fun fullPicture(color: Int) {
            expected.fill(color.toShort())
            repeat(240) { r.offer(row(it,color)); r.drain() }
        }
        val stepMs = 20L
        val ticks = 90_000
        val clockStart = System.nanoTime()
        println("S03 RUN_START wall=$wall ticks=$ticks")
        fullPicture(0xf81f)
        repeat(ticks) { i ->
            when {
                i != 0 && i % 6000 == 0 -> { r.reconnect(); reconnect++; fullPicture(i and 65535) }
                i % 3000 == 1500 -> {
                    r.offer(row(0,0x1234).copyOfRange(0,8));r.drain()
                    r.offer(ByteArray(MidiIngress.LIMIT_BYTES+1));r.drain()
                    assertEquals(0,r.stats.coverage)
                    assertTrue(r.stats.retainedImageMayBeStale)
                    lost++
                    fullPicture(i and 65535)
                }
                else -> {
                    val y = i%240
                    val c = i and 65535
                    val packet = row(y,c)
                    r.offer(packet.copyOfRange(0,8))
                    r.offer(byteArrayOf(0xf8.toByte()))
                    r.offer(packet.copyOfRange(8,packet.size))
                    expected.fill(c.toShort(),y*240,(y+1)*240)
                }
            }
            peakBytes = maxOf(peakBytes,r.queue.depth().peakBytes)
            peakChunks = maxOf(peakChunks,r.queue.depth().peakChunks)
            r.advance(stepMs)
            if (i%1000 == 999) {
                assertEquals(57600,r.stats.coverage)
                assertArrayEquals(expected,r.display)
                rgbChecks++
            }
            if (wall) {
                val due = clockStart + TimeUnit.MILLISECONDS.toNanos((i+1)*stepMs)
                val remaining = due-System.nanoTime()
                if (remaining > 0) TimeUnit.NANOSECONDS.sleep(remaining)
                maxOverrun = maxOf(maxOverrun,System.nanoTime()-due)
                if (i%3000 == 2999) println("S03 HEARTBEAT tick=${i+1} rgbChecks=$rgbChecks")
            }
        }
        r.advance()
        val elapsedMs = TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-clockStart)
        if (wall) {
            assertTrue("wall-clock duration: $elapsedMs ms",elapsedMs >= 1_800_000)
            assertTrue("replay did not sustain timing: ${maxOverrun/1_000_000} ms",maxOverrun < 5_000_000_000L)
        }
        assertArrayEquals(expected,r.display)
        assertEquals(0,r.txAttempts)
        assertEquals(0,r.txBytes)
        assertEquals(30,lost)
        assertEquals(14,reconnect)
        assertEquals(90,rgbChecks)
        assertTrue(peakBytes <= MidiIngress.LIMIT_BYTES && peakChunks <= MidiIngress.LIMIT_CHUNKS)
        println("S03 PASS elapsedMs=$elapsedMs ticks=$ticks losses=$lost reconnects=$reconnect rgbChecks=$rgbChecks peakBytes=$peakBytes peakChunks=$peakChunks dxMs=${maxOverrun/1_000_000} txAttempts=${r.txAttempts} txBytes=${r.txBytes} rgb565leSha256=${hash(r.display)}")
    }

    private class Rig(val queue: MidiIngress = MidiIngress()) : SessionClock, MirrorListener {
        private var millis = 1000L
        val handoff = LatestFrame()
        val display = ShortArray(57600)
        var stats = MirrorStats()
        var txAttempts = 0
            private set
        var txBytes = 0
            private set
        var session = newSession()
            private set
        private fun newSession() = MirrorSession(this,{ txAttempts++; txBytes+=it.size; error("TX attempted in passive test") },this)
            .also {
                it.presentationMode = PresentationMode.ULTRA
                it.configure(Wire.AUTO, maySend=false, watch=false, remote=false)
            }
        fun reconnect() {
            session.close()
            check(stats.coverage == 0 && !stats.retainedImageMayBeStale)
            session = newSession()
        }
        fun offer(b: ByteArray) { queue.offer(b,0,b.size,nanoTime()) }
        fun drain() {
            while (true) when (val item = queue.take()) {
                is MidiIngress.Entry.Chunk -> session.receive(item.bytes,item.receivedNanos,item.queuedNanos)
                is MidiIngress.Entry.Loss -> session.inputLost(item.bytes)
                null -> return
            }
        }
        fun advance(by: Long = 1100L) {
            drain()
            millis+=by
            session.tick()
            handoff.consume(display)
        }
        override fun elapsedMillis() = millis
        override fun nanoTime() = millis*1_000_000L
        override fun frameBuffer(source: FrameBuffer?,timing: FrameTiming?) {
            if (source != null && timing != null) handoff.offer(source,timing)
            else { handoff.clear(); display.fill(0) }
        }
        override fun stats(stats: MirrorStats) { this.stats=stats }
        override fun panel(state: PanelState?) = Unit
        override fun log(line: String) = Unit
        override fun controlSuspended(reason: String) = Unit
    }

    companion object {
        private fun hash(rgb: ShortArray): String {
            val d = MessageDigest.getInstance("SHA-256")
            for (c in rgb) { d.update(c.toByte()); d.update((c.toInt() ushr 8).toByte()) }
            return d.digest().joinToString("") { "%02x".format(it.toInt() and 255) }
        }
        private fun row(y: Int, c: Int): ByteArray = intArrayOf(0xf0,0x7d,0x46,0x53,1,y and 127,y ushr 7,0,0,
            127,c and 127,c ushr 7 and 127,c ushr 14,113,c and 127,c ushr 7 and 127,c ushr 14,0xf7)
            .map(Int::toByte).toByteArray()
    }
}

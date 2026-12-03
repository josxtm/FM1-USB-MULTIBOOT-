package com.josxtm.visorpr.features.feedback

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test

class CaptureFrameGateTest {
    @Test fun noCompletionWithoutClaim() {
        val gate = CaptureFrameGate(1200, 800)
        assertFalse(gate.finishRecording())
        assertTrue(gate.claimRecording(1200, 800))
        assertTrue(gate.finishRecording())
        runBlocking { gate.awaitRecording() }
    }

    @Test fun oneRecordingAcrossManyDraws() {
        repeat(1000) {
            val gate = CaptureFrameGate(1200, 800)
            assertTrue(gate.claimRecording(1200, 800))
            repeat(10) { assertFalse(gate.claimRecording(1200, 800)) }
            assertTrue(gate.finishRecording())
            assertFalse(gate.finishRecording())
            assertFalse(gate.claimRecording(1200, 800))
            assertTrue(gate.validFor(1200, 800))
            gate.cancel()
            assertFalse(gate.validFor(1200, 800))
        }
    }

    @Test fun resizeBeforeDrawCancelsRequest() {
        val gate = CaptureFrameGate(1200, 800)
        assertFalse(gate.claimRecording(800, 1200))
        assertFalse(gate.claimRecording(1200, 800))
        assertFalse(gate.finishRecording())
        assertThrows(CancellationException::class.java) {
            runBlocking { gate.awaitRecording() }
        }
    }

    @Test fun cancellationDuringDrawRejectsLateCompletion() {
        val gate = CaptureFrameGate(1200, 800)
        assertTrue(gate.claimRecording(1200, 800))
        gate.cancel()
        assertFalse(gate.finishRecording())
        assertFalse(gate.validFor(1200, 800))
    }

    @Test fun resizeOrCancelAfterRecordingPreventsDelivery() {
        val gate = CaptureFrameGate(1200, 800)
        assertTrue(gate.claimRecording(1200, 800))
        assertTrue(gate.finishRecording())
        assertFalse(gate.validFor(800, 1200))
        gate.cancel()
        assertFalse(gate.validFor(1200, 800))
    }

    @Test fun failedRecordingNeverBecomesValid() {
        val gate = CaptureFrameGate(1200, 800)
        assertTrue(gate.claimRecording(1200, 800))
        gate.failRecording(IllegalStateException("test"))
        assertFalse(gate.finishRecording())
        assertFalse(gate.validFor(1200, 800))
        assertThrows(IllegalStateException::class.java) {
            runBlocking { gate.awaitRecording() }
        }
    }

    @Test fun invalidSizesRejected() {
        for ((w,h) in listOf(0 to 100, -1 to 100, 4097 to 1, 4096 to 4096)) {
            assertThrows(IllegalArgumentException::class.java) { CaptureFrameGate(w,h) }
        }
    }
}

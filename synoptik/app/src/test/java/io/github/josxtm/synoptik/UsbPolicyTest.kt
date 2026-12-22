package io.github.josxtm.synoptik

import org.junit.Assert.*
import org.junit.Test

class UsbPolicyTest {
    private val full = UsbProfile(1920, 1080, 30)
    private val ultra = UsbProfile(3840, 2160, 30)
    private val hd = UsbProfile(1280, 720, 30)

    @Test fun selectsDetailOrFullHdAccordingToPreference() {
        val slow = full.copy(fps = 15)
        assertEquals(listOf(ultra, full, slow, hd), profiles(listOf(ultra, slow, hd, full, full)))
        assertEquals(listOf(full, slow, hd, ultra), profiles(listOf(ultra, slow, hd, full, full), false))
        assertEquals(8294400, full.bytes)
        assertEquals(33177600, ultra.bytes)
    }

    @Test fun rejectsUnsafeSizesAndRates() {
        assertTrue(profiles(listOf(full.copy(width = Int.MAX_VALUE), full.copy(height = 0),
            full.copy(fps = 0), full.copy(fps = 60))).isEmpty())
    }

    @Test fun expiresAtDeadlineAndRejectsFutureTimestamps() {
        assertTrue(freshUsbFrame(549, 100))
        assertFalse(freshUsbFrame(550, 100))
        assertFalse(freshUsbFrame(99, 100))
    }
}

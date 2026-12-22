package io.github.josxtm.synoptik

import android.graphics.Bitmap
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import synoptik.contract.Point as Corner
import synoptik.contract.Quad

@RunWith(AndroidJUnit4::class)
class PublicationTest {
    @Test fun delayedCropAndIndependentExpiry() {
        val gate = UsbPublication()
        val first = gate.begin()
        var writes = 0
        fun publish(id: Long, sequence: Long) =
            gate.publish(UsbStamp(id, sequence), 100, 110) { writes++ }
        assertTrue(publish(first, 2))
        assertFalse(publish(first, 1))
        assertFalse(publish(first, 2))
        val delayed = UsbStamp(first, 3)
        Thread { gate.invalidate(first) }.apply { start(); join() }
        assertFalse(gate.publish(delayed, 110, 120) { writes++ })
        val second = gate.begin()
        gate.invalidate(first)
        assertFalse(gate.publish(delayed, 110, 130) { writes++ })
        assertTrue(publish(second, 1))
        assertFalse(gate.publish(UsbStamp(second, 2), 100, 550) { writes++ })
        gate.close()
        assertFalse(publish(second, 3))
        assertEquals(2, writes)

        val bitmap = Bitmap.createBitmap(2, 2, Bitmap.Config.ARGB_8888)
        val (a, b) = defaultRegions(false)
        val outputs = listOf(Rectified(a, bitmap, received = 100), Rectified(b, bitmap, received = 300))
        assertSame(outputs, outputs.expire(549))
        val fresh = outputs.expire(550)
        assertNull(fresh[0].image)
        assertSame(bitmap, fresh[1].image)
        assertNull(fresh.expire(750)[1].image)
        bitmap.recycle()
    }

    @Test fun missingHousingAndCrossingRequireReconfirmation() {
        fun quad(x: Double) = Quad(Corner(x, .1), Corner(x + .2, .1),
            Corner(x + .2, .3), Corner(x, .3))
        val positions = mapOf("A" to quad(.1), "B" to quad(.6))
        val guard = IdentityGuard()
        guard.confirm(positions.keys, 0)
        assertEquals(setOf("A"), guard.observe(10, positions - "A", emptySet()))
        assertEquals(setOf("A"), guard.observe(20, positions, emptySet()))
        guard.confirm(positions.keys, 30)
        assertTrue(guard.observe(40, positions, emptySet()).isEmpty())
        assertEquals(positions.keys, guard.observe(50, positions + ("A" to quad(.5)), emptySet()))
        assertEquals(positions.keys, guard.observe(60, positions, emptySet()))
        guard.confirm(positions.keys, 70)
        assertEquals(positions.keys, guard.observe(520, positions, emptySet()))
    }
}

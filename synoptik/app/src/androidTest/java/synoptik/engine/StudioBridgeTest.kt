package synoptik.engine

import android.graphics.Bitmap
import android.os.SystemClock
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import io.github.josxtm.synoptik.*
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.opencv.android.OpenCVLoader
import org.opencv.android.Utils
import java.io.File
import java.util.UUID

@RunWith(AndroidJUnit4::class)
class StudioBridgeTest {
    @Test fun calibrationRestoresWithoutReusingIdentity() {
        assertTrue(OpenCVLoader.initLocal())
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val directory = File(context.cacheDir, UUID.randomUUID().toString())
        assertTrue(directory.mkdir())
        val ref = housing()
        val bitmap = Bitmap.createBitmap(360, 260, Bitmap.Config.ARGB_8888)
        try {
            Utils.matToBitmap(ref, bitmap)
            val regions = defaultRegions(false)
            val region = regions.first().copy(corners = lcd.map {
                Point((it.x / 359).toFloat(), (it.y / 259).toFloat())
            })
            fun scan(action: OpticalAction) = OpticalCapture("usb:test", directory).use {
                it.process(UsbImage(bitmap, SystemClock.elapsedRealtime(), UsbStamp(1, 1)), regions, action)
            }
            val first = scan(OpticalAction.Learn(bitmap, region)).choices.single()
            val restored = scan(OpticalAction.Scan)
            assertTrue(restored.panels.isEmpty())
            val next = restored.choices.single()
            assertNotEquals(first.frame.sessionId, next.frame.sessionId)
            val targets = mapOf("A" to next)
            assertNull(resolve(mapOf("A" to first), restored.choices))
            assertEquals(targets, resolve(targets, restored.choices))
            assertNull(resolve(targets + ("B" to next), restored.choices))
            assertNull(resolve(targets, listOf(next.copy(frame = next.frame.copy(
                hostTimeNs = next.frame.hostTimeNs + 450_000_000L)))))
        } finally {
            bitmap.recycle()
            ref.release()
            directory.deleteRecursively()
        }
    }
}

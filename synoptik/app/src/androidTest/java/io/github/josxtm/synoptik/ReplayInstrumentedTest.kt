package io.github.josxtm.synoptik

import android.graphics.Bitmap
import android.graphics.Color
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ReplayInstrumentedTest {
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext

    @Test fun decodingAndRectifyingTwoRegionsUsesIndependentOutputs() {
        ReplaySource(context, null).use { replay ->
            assertEquals(8000L, replay.durationMs)
            val frame = requireNotNull(replay.frame(0))
            val secondFrame = requireNotNull(replay.frame(2400))
            assertEquals(640, frame.width)
            assertEquals(360, frame.height)
            assertFalse(frame.sameAs(secondFrame))
            val snapshot = frame.copy(Bitmap.Config.ARGB_8888, false)
            val (a, b) = defaultRegions(true)
            val square = requireNotNull(rectify(frame, a))
            val wide = requireNotNull(rectify(frame, b))
            assertEquals(480, square.width)
            assertEquals(480, square.height)
            assertEquals(480, wide.width)
            assertEquals(270, wide.height)
            assertNull(rectify(frame, a.copy(corners = a.corners.reversed())))
            assertTrue(frame.sameAs(snapshot))
        }
    }

    @Test fun projectiveMapPlacesTheSourceCornersOnTheOutputCorners() {
        val frame = Bitmap.createBitmap(320, 240, Bitmap.Config.ARGB_8888)
        frame.eraseColor(Color.BLACK)
        val positions = listOf(54 to 42, 226 to 26, 274 to 184, 70 to 202)
        val colors = listOf(Color.RED, Color.GREEN, Color.BLUE, Color.YELLOW)
        positions.zip(colors).forEach { (point, color) ->
            for (dy in -6..6) for (dx in -6..6) frame.setPixel(point.first + dx, point.second + dy, color)
        }
        val region = ManualRegion("A", PanelAspect.Wide, positions.map { Point(it.first / 319f, it.second / 239f) })
        val output = requireNotNull(rectify(frame, region))
        val right = output.width - 2
        val bottom = output.height - 2
        val mapped = listOf(1 to 1, right to 1, right to bottom, 1 to bottom)
        assertEquals(colors, mapped.map { (x, y) -> output.getPixel(x, y) })
    }

    @Test fun savedRegionsAreScopedToTheVideoAndSurviveStoreRecreation() {
        val source = "content://test.synoptik/geometry"
        val defaults = defaultRegions(false)
        val changed = listOf(defaults[0].copy(aspect = PanelAspect.Portrait), defaults[1])
        try {
            assertTrue(RegionStore(context).save(source, changed))
            assertEquals(changed, RegionStore(context).load(source))
            assertEquals(defaults, RegionStore(context).load("content://test.synoptik/another"))
        } finally {
            RegionStore(context).save(source, defaults)
        }
    }
}

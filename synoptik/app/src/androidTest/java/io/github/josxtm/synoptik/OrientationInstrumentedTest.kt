package io.github.josxtm.synoptik

import android.graphics.Bitmap
import android.graphics.Color
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class OrientationInstrumentedTest {
    @Test fun asymmetricCornerPixelsAcrossAllOrientations() {
        val frame = Bitmap.createBitmap(320, 240, Bitmap.Config.ARGB_8888)
        frame.eraseColor(Color.BLACK)
        val positions = listOf(54 to 42, 226 to 26, 274 to 184, 70 to 202)
        val colors = listOf(Color.RED, Color.GREEN, Color.BLUE, Color.YELLOW)
        positions.zip(colors).forEach { (point, color) ->
            for (dy in -6..6) for (dx in -6..6) frame.setPixel(point.first + dx, point.second + dy, color)
        }
        try {
            for (t in 0..3) for (h in listOf(false,true)) for (v in listOf(false,true)) {
                val region = ManualRegion("A", PanelAspect.Wide,
                    positions.map { Point(it.first / 319f, it.second / 239f) },
                    turns = t, mirrorX = h, mirrorY = v)
                val image = requireNotNull(rectify(frame, region))
                try {
                    assertEquals(480, image.width)
                    assertEquals(270, image.height)
                    val x = image.width - 2
                    val y = image.height - 2
                    var expected = colors
                    repeat(t) { expected = listOf(expected[3],expected[0],expected[1],expected[2]) }
                    if (h) expected = listOf(expected[1],expected[0],expected[3],expected[2])
                    if (v) expected = listOf(expected[3],expected[2],expected[1],expected[0])
                    assertEquals("turns=$t H=$h V=$v", expected,
                        listOf(image.getPixel(1,1),image.getPixel(x,1),image.getPixel(x,y),image.getPixel(1,y)))
                } finally { image.recycle() }
            }
        } finally { frame.recycle() }
    }

    @Test fun orientationPersistsIndependentlyAndLegacyDefaultsToIdentity() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val prefs = context.getSharedPreferences("studio", android.content.Context.MODE_PRIVATE)
        val source = "usb:orientation-test"
        val key = "usb-v1-$source"
        val original = prefs.getString(key,null)
        try {
            val defaults = defaultRegions(false)
            val a = defaults[0].copy(turns=3,mirrorX=true)
            val b = defaults[1].copy(turns=2,mirrorY=true)
            assertTrue(RegionStore(context).save(source,listOf(a,b)))
            assertEquals(listOf(a,b),RegionStore(context).load(source))
            val old = org.json.JSONObject(requireNotNull(prefs.getString(key,null)))
            val regions = old.getJSONArray("regions")
            for (i in 0 until regions.length()) {
                regions.getJSONObject(i).apply { remove("turns"); remove("mirrorX"); remove("mirrorY") }
            }
            assertTrue(prefs.edit().putString(key,old.toString()).commit())
            assertEquals(defaults,RegionStore(context).load(source))
        } finally {
            val edit = prefs.edit()
            if (original == null) edit.remove(key) else edit.putString(key,original)
            edit.commit()
        }
    }
}

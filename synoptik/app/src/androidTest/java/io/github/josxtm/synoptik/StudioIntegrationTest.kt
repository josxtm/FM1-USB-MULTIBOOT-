package io.github.josxtm.synoptik

import android.graphics.Bitmap
import android.os.SystemClock
import android.view.WindowInsets
import androidx.activity.compose.setContent
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.lifecycle.Lifecycle
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.filters.SdkSuppress
import androidx.test.platform.app.InstrumentationRegistry
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import kotlinx.coroutines.channels.Channel
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class StudioIntegrationTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()

    @Test fun delayedCropCannotReappearInStudio() {
        val bitmap = Bitmap.createBitmap(320, 240, Bitmap.Config.ARGB_8888)
        val frames = Channel<UsbStamp>(Channel.UNLIMITED)
        val pending = CountDownLatch(1)
        val release = CountDownLatch(1)
        val delivered = AtomicInteger()
        val processed = AtomicInteger()
        val started = CountDownLatch(1)
        lateinit var gate: UsbPublication
        var generation = 0L
        // Synthetic transport and assignment, real rectifier and Studio collector.
        val session = object : OpticalSession {
            var assigned = true
            override fun close() { assigned = false }
            override fun process(input: UsbImage, regions: List<ManualRegion>, action: OpticalAction?): OpticalOutput {
                processed.incrementAndGet()
                if (!assigned) return OpticalOutput(label = "Reconfirmar")
                val crops = regions.map { Rectified(it, rectify(input.image, it), received = input.received) }
                if (input.stamp.sequence == 2L) {
                    pending.countDown()
                    check(release.await(10, TimeUnit.SECONDS))
                }
                return OpticalOutput(crops, label = "A/B")
            }
        }
        val activity = ui.activity
        val store = RegionStore(activity)
        ui.runOnIdle {
            activity.setContent {
                MaterialTheme {
                    Studio("usb:test", true, store, usb = true, startAutomatic = true,
                        createOptics = { _, _ -> session },
                        stream = { _, _, publication, emit ->
                            gate = publication
                            generation = gate.begin()
                            started.countDown()
                            for (stamp in frames) {
                                emit("USB", UsbImage(bitmap, SystemClock.elapsedRealtime(), stamp))
                                delivered.incrementAndGet()
                            }
                        })
                }
            }
        }
        ui.waitForIdle()
        assertTrue(started.await(5, TimeUnit.SECONDS))
        val first = generation
        fun issue(id: Long, sequence: Long) {
            check(frames.trySend(UsbStamp(id, sequence)).isSuccess)
        }
        issue(first, 1)
        ui.waitUntil(5000) { delivered.get() == 1 }
        ui.onNodeWithContentDescription("A").assertIsDisplayed()
        ui.onNodeWithContentDescription("B").assertIsDisplayed()
        issue(first, 2)
        try {
            assertTrue(pending.await(5, TimeUnit.SECONDS))
            ui.runOnUiThread {
                gate.invalidate(first)
                generation = gate.begin()
            }
        } finally {
            release.countDown()
        }
        ui.waitUntil(5000) { delivered.get() == 2 }
        ui.onNodeWithContentDescription("A").assertDoesNotExist()
        ui.onNodeWithContentDescription("B").assertDoesNotExist()
        ui.onNodeWithText("USB · Desconectada").assertIsDisplayed()
        issue(generation, 1)
        issue(first, 3)
        ui.waitUntil(5000) { delivered.get() == 4 }
        ui.onNodeWithText("Reconfirmar").assertIsDisplayed()
        assertEquals(3, processed.get())
        val oldGate = gate
        ui.activityRule.scenario.moveToState(Lifecycle.State.CREATED)
        assertFalse(oldGate.accepts(UsbStamp(generation, 2)))
        ui.activityRule.scenario.moveToState(Lifecycle.State.RESUMED)
        ui.onNodeWithContentDescription("A").assertDoesNotExist()
        ui.onNodeWithContentDescription("B").assertDoesNotExist()
    }

    @SdkSuppress(minSdkVersion = 30)
    @Test fun immersiveDesktopFreezesLayoutAndRestoresAfterRecreation() {
        val prefs = ui.activity.getSharedPreferences("desktop", 0)
        val before = prefs.all
        ui.onNodeWithText("Escritorio libre", substring = true).performClick()
        val a = ui.onNodeWithTag("panel-A")
        val b = ui.onNodeWithTag("panel-B")
        fun bounds() = a.fetchSemanticsNode().boundsInRoot
        val original = bounds()
        val other = b.fetchSemanticsNode().boundsInRoot
        a.performTouchInput { swipe(center, center + Offset(width * .32f, 0f)) }
        assertTrue("Move $original -> ${bounds()} saved=${prefs.all}", bounds().left > original.left)
        ui.onNodeWithTag("resize-A").assertWidthIsAtLeast(48.dp).assertHeightIsAtLeast(48.dp)
            .performTouchInput { swipe(center, center - Offset(original.width * .3f, original.height * .25f)) }
        val savedBounds = bounds()
        assertTrue("Resize $original -> $savedBounds saved=${prefs.all}",
            savedBounds.width < original.width && savedBounds.height < original.height)
        assertEquals(other, b.fetchSemanticsNode().boundsInRoot)
        val saved = prefs.all
        assertNotEquals(before, saved)
        ui.onNodeWithText("Bloquear Studio").performClick()
        ui.onNodeWithTag("resize-A").assertDoesNotExist()
        fun waitForBars(visible: Boolean) {
            val decor = ui.activity.window.decorView
            ui.waitUntil(5000) {
                var ready = false
                InstrumentationRegistry.getInstrumentation().runOnMainSync {
                    val bars = decor.rootWindowInsets
                    ready = bars != null && bars.isVisible(WindowInsets.Type.statusBars()) == visible &&
                        bars.isVisible(WindowInsets.Type.navigationBars()) == visible
                }
                ready
            }
        }
        waitForBars(false)
        val locked = bounds()
        a.performTouchInput {
            swipe(center, center + Offset(width * .3f, 0f))
            swipe(bottomRight - Offset(10f, 10f), center)
        }
        assertEquals(locked, bounds())
        assertEquals(saved, prefs.all)
        ui.onNodeWithText("Salir").performClick()
        ui.onNodeWithText("Salir del bloqueo").performClick()
        waitForBars(true)
        ui.activityRule.scenario.recreate()
        waitForBars(true)
        // The system can move the entire desktop. Check the actual saved coordinate space.
        val desk = ui.onNodeWithTag("desktop").fetchSemanticsNode().boundsInRoot
        for ((index, id) in listOf("A", "B").withIndex()) {
            val panel = ui.onNodeWithTag("panel-$id").assertIsDisplayed().fetchSemanticsNode().boundsInRoot
            fun value(field: String, fallback: Float) = saved["demo/$id/$field"] as? Float ?: fallback
            assertEquals("x $id", value("x", index * .5f) * desk.width, panel.left - desk.left, 1f)
            assertEquals("y $id", value("y", 0f) * desk.height, panel.top - desk.top, 1f)
            assertEquals("width $id", value("w", .5f) * desk.width, panel.width, 1f)
            assertEquals("height $id", value("h", .8f) * desk.height, panel.height, 1f)
        }
        assertEquals(saved, prefs.all)
    }
}

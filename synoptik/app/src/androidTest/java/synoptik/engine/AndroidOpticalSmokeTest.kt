package synoptik.engine

import android.graphics.Bitmap
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import io.github.josxtm.synoptik.ReplaySource
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.opencv.android.OpenCVLoader
import org.opencv.android.Utils
import org.opencv.core.Core
import org.opencv.core.Mat
import synoptik.contract.*

/** Debug-only integration smoke tests. Synthetic and replay, never physical LIVE. */
@RunWith(AndroidJUnit4::class)
class AndroidOpticalSmokeTest {
    @Before fun loadNative() {
        assertTrue("OpenCV native library failed to load", OpenCVLoader.initLocal())
        assertEquals("4.12.0", Core.VERSION)
        Core.setNumThreads(2)
    }

    private val session = ActiveSession("synthetic", "android-smoke", SourceKind.SYNTHETIC)
    private fun meta(seq: Int, w: Int = W, h: Int = H) = FrameMeta(
        session.sourceId, session.sessionId, seq.toLong(), seq*100_000_000L,
        ClockOrigin.HOST_RECEIPT, session.kind, w, h
    )

    @Test fun bitmapBridgeAndBlankNegative() {
        val bitmap = Bitmap.createBitmap(640, 360, Bitmap.Config.ARGB_8888)
        bitmap.eraseColor(android.graphics.Color.BLACK)
        val frame = Mat()
        try {
            Utils.bitmapToMat(bitmap, frame)
            assertEquals(640, frame.cols())
            assertEquals(360, frame.rows())
            assertEquals(4, frame.channels())
            GenericScan.discover(frame, meta(0, frame.cols(), frame.rows())).use { scan ->
                assertTrue("Blank frame must not create proposals", scan.proposals.isEmpty())
            }
        } finally {
            frame.release()
            bitmap.recycle()
        }
    }

    @Test fun nativeDetectionTrackingAndFreshnessForTwoSyntheticPanels() {
        val ref = housing()
        try {
            OpticalEngine(session, ref, calibration, singleDevice=false).use { engine ->
                val a = Device(38)
                val b = Device(515, blue=true, tilt=-7)
                scene(ref, a, b) { frame, truth ->
                    engine.process(frame, meta(0), scan=true).use { result ->
                        assertEquals(2, result.candidates.size)
                        val selected = result.candidates.sortedBy { it.quad.tl.x }
                        // Left/right identity is known from this generated test, not a production rule.
                        selected.forEachIndexed { index, c ->
                            assertTrue(iou(c.quad.pixels(W,H), truth[index]) >= .8)
                        }
                        engine.confirm(mapOf("A" to selected[0], "B" to selected[1]))
                    }
                }
                scene(ref, a.copy(x=41,page=1), b.copy(page=5)) { frame, _ ->
                    val now = meta(1)
                    engine.process(frame, now).use { result ->
                        assertEquals(setOf("A","B"), result.panels.keys)
                        result.panels.forEach { (id, panel) ->
                            val pixels = requireNotNull(panel.pixelsAt(session, now.hostTimeNs))
                            assertEquals(240,pixels.rows())
                            assertEquals(240,pixels.cols())
                            val color = Core.mean(pixels)
                            assertTrue(if(id=="A") color.`val`[2] > color.`val`[0]+100
                                else color.`val`[0] > color.`val`[2]+100)
                            assertFalse(presentation(panel.observation,session,now.hostTimeNs).live)
                            assertNull(panel.pixelsAt(session, now.hostTimeNs+500_000_000L))
                            assertNull(panel.pixelsAt(null, now.hostTimeNs))
                        }
                    }
                }
                scene(ref, a.copy(cover=Cover.LCD), b.copy(page=6)) { frame, _ ->
                    val now = meta(2)
                    engine.process(frame, now).use { result ->
                        assertNull(result.panels.getValue("A").pixelsAt(session, now.hostTimeNs))
                        assertNotNull(result.panels.getValue("B").pixelsAt(session, now.hostTimeNs))
                    }
                }
            }
        } finally { ref.release() }
    }

    @Test fun bundledReplayCrossesBitmapToNativeScanBoundary() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        ReplaySource(context, null).use { replay ->
            val bitmap = requireNotNull(replay.frame(2400))
            val frame = Mat()
            try {
                Utils.bitmapToMat(bitmap, frame)
                val m = meta(0, frame.cols(), frame.rows()).copy(kind=SourceKind.REPLAY)
                GenericScan.discover(frame, m).use { scan ->
                    assertEquals(m,scan.frame)
                    assertTrue(scan.proposals.size <= 8)
                    // No ground truth for this demo: do not certify its detection rate.
                    scan.proposals.forEach { p ->
                        assertEquals(4,p.corners.size)
                        assertTrue(p.samplingMinPx > 0)
                    }
                }
            } finally {
                frame.release()
                bitmap.recycle()
            }
        }
    }
}

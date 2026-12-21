package synoptik.engine

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.opencv.android.OpenCVLoader
import org.opencv.core.*
import org.opencv.imgproc.Imgproc
import synoptik.contract.ActiveSession
import synoptik.contract.ClockOrigin
import synoptik.contract.FrameMeta
import synoptik.contract.SourceKind

@RunWith(AndroidJUnit4::class)
class PhysicalOrientationTest {
    @Test fun physicalCornersFollowHousingWithBlankLcd() {
        assertTrue(OpenCVLoader.initLocal())
        Core.setNumThreads(2)
        withMats {
            val ref = housing().temp()
            val session = ActiveSession("test", "angle", SourceKind.SYNTHETIC)
            for (angle in listOf(0, 37, 90, 135, 180, 227, 270, 315)) {
                val transform = Imgproc.getRotationMatrix2D(Point(180.0, 130.0), angle.toDouble(), 1.0).temp()
                transform.put(0, 2, transform.get(0, 2)[0] + 120)
                transform.put(1, 2, transform.get(1, 2)[0] + 170)
                val image = Mat().temp()
                Imgproc.warpAffine(ref, image, transform, Size(600.0, 600.0))
                val truth = MatOfPoint2f().temp()
                Core.transform(MatOfPoint2f(*lcd.toTypedArray()).temp(), truth, transform)
                OpticalEngine(session, ref, calibration).use { engine ->
                    val meta = FrameMeta("test", "angle", 0, 0, ClockOrigin.HOST_RECEIPT, session.kind, 600, 600)
                    engine.process(image, meta).use { result ->
                        val corners = result.candidates.single().quad.pixels(600, 600)
                        corners.zip(truth.toList()).forEach { (actual, expected) ->
                            assertTrue("Physical orientation at $angle", actual.distance(expected) < 2)
                        }
                    }
                }
            }
        }
    }
}

package synoptik.engine

import org.opencv.core.*
import org.opencv.imgproc.Imgproc
import synoptik.contract.ClockOrigin
import synoptik.contract.FrameMeta
import synoptik.contract.SourceKind
import kotlin.random.Random

private fun meta(seq: Int, w: Int = W, h: Int = H) = FrameMeta(
    "discovery", "test", seq.toLong(), seq*40_000_000L, ClockOrigin.HOST_RECEIPT, SourceKind.SYNTHETIC, w, h
)

private fun ScreenProposal.points(w: Int = W, h: Int = H) =
    corners.map { Point(it.x * (w-1), it.y * (h-1)) }

// Independent of the learned housing fixture. Vary polarity, perspective and content.
private fun Mats.screen(frame: Mat, x: Int, width: Int, height: Int, tilt: Int, dark: Boolean): List<Point> {
    val bright = Scalar.all(210.0)
    val faint = Scalar.all(24.0)
    val tile = Mat(100, 160, CvType.CV_8U, if (dark) faint else bright).temp()
    for (col in 0..1) for (row in 0..1) {
        Imgproc.putText(tile, ((x+row+col)%10).toString(), Point(24.0+col*80, 40.0+row*43),
            Imgproc.FONT_HERSHEY_SIMPLEX, .9, if (dark) bright else faint, 3, Imgproc.LINE_AA)
    }
    val l = x.toDouble()
    val r = l + width
    val b = 90.0 + height
    val q = listOf(Point(l+tilt,90.0), Point(r,90.0+tilt), Point(r-tilt,b), Point(l,b-tilt))
    val h = Imgproc.getPerspectiveTransform(MatOfPoint2f(Point(), Point(159.0,0.0),
        Point(159.0,99.0), Point(0.0,99.0)).temp(), MatOfPoint2f(*q.toTypedArray()).temp()).temp()
    Imgproc.warpPerspective(tile, frame, h, frame.size(), Imgproc.INTER_LINEAR, Core.BORDER_TRANSPARENT)
    return q
}

private fun proposals() {
    val random = Random(31)
    var matched = 0
    var extra = 0
    var minimum = 1.0
    repeat(100) { i -> withMats {
        val dark = i % 2 == 0
        val frame = Mat(H, W, CvType.CV_8U, Scalar.all(if (dark) 180.0 else 34.0)).temp()
        val expected = mutableListOf<List<Point>>()
        if (i < 80) {
            val side = random.nextInt(82,196)
            expected.add(screen(frame, random.nextInt(40,140), side, side, random.nextInt(-12,13), dark))
            if (i >= 40) {
                expected.add(screen(frame, 480+i, 265, 87, random.nextInt(-8,9), dark))
            }
        } else when (i % 4) {
            0 -> Unit
            1 -> Imgproc.rectangle(frame, Point(56.0,76.0), Point(210.0,245.0), Scalar.all(250.0), -1)
            2 -> Imgproc.circle(frame, Point(225.0,141.0), 90, Scalar.all(0.0), 7)
            3 -> screen(frame, -80, 152, 152, 2, dark)
        }
        val original = frame.clone().temp()
        GenericScan.discover(frame, meta(i)).use { scan ->
            check(Core.norm(frame, original, Core.NORM_INF) == 0.0)
            val found = scan.proposals.map { it.points() }.toMutableList()
            for (q in expected) {
                val best = found.maxByOrNull { iou(q, it) } ?: continue
                val overlap = iou(q, best)
                if (overlap >= .8) {
                    minimum = minOf(minimum, overlap)
                    matched++
                    found.remove(best)
                }
            }
            extra += found.size
        }
    } }
    println("generic scan frames=100 negatives=20 correct=$matched/120 extras=$extra minMatchedIoU=$minimum")
    check(matched >= 114 && extra == 0)
}

private fun calibrate(ref: Mat) = withMats {
    val frame = Mat(H, W, CvType.CV_8UC3, Scalar.all(18.0)).temp()
    val a = draw(frame, ref, Device(42))
    draw(frame, ref, Device(500, blue=true))
    val frozen = GenericScan.discover(frame, meta(0))
    val pick = frozen.proposals.maxBy { iou(it.points(), a) }
    check(iou(pick.points(), a) >= .9)
    check(runCatching { frozen.calibrate(pick,4,OpticalProfile.FM1) }.isFailure)
    GenericScan.discover(frame, meta(0)).use { other ->
        check(runCatching { other.calibrate(pick,0,OpticalProfile.FM1) }.isFailure)
    }
    // The calling source recycles its input while the user is choosing.
    frame.setTo(Scalar.all(0.0))
    frozen.calibrate(pick,0,OpticalProfile.FM1).use { engine ->
        frozen.close()
        check(runCatching { frozen.calibrate(pick,0,OpticalProfile.FM1) }.isFailure)
        check(runCatching { engine.process(frame,meta(0)) }.isFailure)
        val left = Device(50, page=4)
        val right = Device(513, blue=true, page=7)
        scene(ref, left, right) { next, truth ->
            val detected = engine.process(next,meta(1))
            check(detected.panels.isEmpty() && detected.candidates.size == 2)
            val candidates = detected.candidates.sortedBy { it.quad.tl.x }
            candidates.forEachIndexed { index, candidate ->
                check(candidate.profileId == "fm1" && iou(candidate.quad.pixels(W,H), truth[index]) > .8)
            }
            engine.confirm(mapOf("A" to candidates[0], "B" to candidates[1]))
        }
        scene(ref, left.copy(page=6), right.copy(page=8)) { next, _ ->
            val result = engine.process(next,meta(2))
            check(!result.scanned)
            for ((id,panel) in result.panels) {
                val crop = checkNotNull(panel.pixelsAt(engine.session,meta(2).hostTimeNs))
                val color = Core.mean(crop)
                check((color.`val`[2] > color.`val`[0]) == (id=="A"))
            }
            check(result.panels.size == 2)
        }
    }
    println("PASS frozen selection, two detections after calibration, explicit assignment, LK")
}

private fun scaledScan() = withMats {
    val original = Mat(H, W, CvType.CV_8U, Scalar.all(22.0)).temp()
    val q = screen(original, 120, 150, 150, 6, false)
    val scaled = Mat().temp()
    Imgproc.resize(original, scaled, Size(), 4.0, 4.0)
    val rgba = Mat().temp()
    Imgproc.cvtColor(scaled, rgba, Imgproc.COLOR_GRAY2RGBA)
    val w = rgba.cols()
    val h = rgba.rows()
    check(runCatching { GenericScan.discover(rgba,meta(0)) }.isFailure)
    GenericScan.discover(rgba,meta(0,w,h)).use { scan ->
        val p = scan.proposals.single()
        check(iou(p.points(w,h), q.map { Point(it.x*4,it.y*4) }) > .9)
        check(p.samplingMinPx > 500)
        // No usable housing features outside the active display.
        check(runCatching { scan.calibrate(p,0,OpticalProfile.FM1) }.isFailure)
    }
    println("PASS original sampling and scale, featureless reference rejected")
}

internal fun genericTests(ref: Mat) {
    proposals()
    scaledScan()
    calibrate(ref)
}

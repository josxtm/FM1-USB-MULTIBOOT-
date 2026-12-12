package synoptik.engine

import org.opencv.core.Core
import org.opencv.core.Mat
import org.opencv.core.MatOfByte
import org.opencv.core.MatOfInt
import org.opencv.core.MatOfPoint2f
import org.opencv.core.Point
import org.opencv.core.Scalar
import org.opencv.core.Size
import org.opencv.imgcodecs.Imgcodecs
import org.opencv.imgproc.Imgproc
import synoptik.contract.ActiveSession
import synoptik.contract.ClockOrigin
import synoptik.contract.FrameMeta
import synoptik.contract.SourceKind
import synoptik.contract.State

// Capture-like distortions applied AFTER projection. Never encode or read private media.
private enum class Condition(val covered: Boolean = false) {
    CLEAN, DIM, BLUR, JPEG, COMBINED, STRIPES(true), NOISE(true), LIGHT(true), HALF(true)
}

private fun Mats.distort(frame: Mat, condition: Condition): Mat {
    if (condition == Condition.DIM || condition == Condition.COMBINED) {
        frame.convertTo(frame, -1, .56, 12.0)
    }
    if (condition == Condition.BLUR || condition == Condition.COMBINED) {
        Imgproc.GaussianBlur(frame, frame, Size(5.0, 5.0), 1.15)
    }
    if (condition == Condition.JPEG || condition == Condition.COMBINED) {
        val buffer = MatOfByte().temp()
        val params = MatOfInt(Imgcodecs.IMWRITE_JPEG_QUALITY, 45).temp()
        check(Imgcodecs.imencode(".jpg", frame, buffer, params))
        return Imgcodecs.imdecode(buffer, Imgcodecs.IMREAD_COLOR).temp()
    }
    return frame
}

// Simulate a patterned object covering the LCD and extending across the bezel.
// The rest of the housing remains available for detection.
private fun Mats.obstruct(frame: Mat, q: List<Point>, condition: Condition) {
    val rect = Imgproc.boundingRect(MatOfPoint2f(*q.toTypedArray()).temp())
    val area = frame.submat(rect.y-16, rect.y+rect.height+16, rect.x-16, rect.x+rect.width+16).temp()
    when (condition) {
        Condition.STRIPES -> {
            area.setTo(Scalar.all(32.0))
            for (x in -area.rows()..area.cols() step 12) {
                Imgproc.line(area, Point(x.toDouble(), 0.0),
                    Point((x+area.rows()).toDouble(), area.rows().toDouble()), Scalar.all(203.0), 5)
            }
        }
        Condition.NOISE -> Core.randu(area, 20.0, 230.0)
        Condition.LIGHT -> area.setTo(Scalar.all(255.0))
        Condition.HALF -> area.colRange(area.cols()/2, area.cols()).temp().setTo(Scalar.all(128.0))
        else -> error("Expected obstruction")
    }
}

internal fun stress(ref: Mat) {
    val session = ActiveSession("stress", "one", SourceKind.SYNTHETIC)
    Core.setRNGSeed(31)
    var seq = 0L
    fun clock(): FrameMeta {
        val n = seq++
        return FrameMeta(session.sourceId, session.sessionId, n, n * 40_000_000L,
            ClockOrigin.HOST_RECEIPT, session.kind, W, H)
    }
    val flowTimes = mutableListOf<Long>()
    val errors = mutableListOf<Double>()
    fun checkGeometry(panel: Panel, expected: List<Point>) {
        val info = panel.diagnostics
        check(info.issue == PanelIssue.LOW_SAMPLING && panel.observation.state == State.DEGRADED)
        val corners = checkNotNull(info.quad).pixels(W, H)
        check(iou(corners, expected) >= .8)
        check(kotlin.math.abs(checkNotNull(info.samplingMinPx) - corners.sides().min()) < .01)
        errors.add(corners.indices.maxOf { corners[it].distance(expected[it]) })
    }
    var leaked = 0
    var dropped = 0
    var misses = 0
    var extras = 0
    OpticalEngine(session, ref, calibration).use { engine ->
        val left = Device(38)
        val right = Device(510, blue = true, tilt = -7)
        scene(ref, left, right) { frame, _ ->
            val candidates = engine.process(frame, clock()).candidates.sortedBy { it.quad.tl.x }
            check(candidates.size == 2)
            engine.confirm(mapOf("A" to candidates.first(), "B" to candidates.last()))
        }
        for (condition in Condition.values()) {
            val covered = condition.covered
            var shown = 0
            var isolated = 0
            repeat(6) { i ->
                val a = left.copy(x = 38 + i * 2, tilt = 3 + i * 2, page = i)
                val b = right.copy(y = 68 + i, page = 5 + i)
                scene(ref, a, b) { frame, truth ->
                    withMats {
                        if (covered) obstruct(frame, truth[0], condition)
                        val input = distort(frame, condition)
                        val meta = clock()
                        val start = System.nanoTime()
                        engine.process(input, meta, scan = i % 3 == 0).use { result ->
                            if (!result.scanned) flowTimes.add(System.nanoTime() - start)
                            if (result.scanned && !covered) {
                                val found = result.candidates.map { it.quad.pixels(W, H) }.toMutableList()
                                for (q in truth) {
                                    val match = found.firstOrNull { iou(q, it) >= .8 }
                                    if (match == null) misses++ else found.remove(match)
                                }
                                extras += found.size
                            }
                            val panel = result.panels.getValue("A")
                            val pixels = panel.pixelsAt(session, meta.hostTimeNs)
                            if (pixels != null) {
                                shown++
                                if (!covered) {
                                    val color = Core.mean(pixels)
                                    check(color.`val`[2] > color.`val`[0])
                                    checkGeometry(panel, truth[0])
                                }
                            } else {
                                check(panel.observation.state == State.LOST && !panel.observation.pixelsReady)
                                if (covered) check(panel.diagnostics.issue == PanelIssue.LCD_BOUNDARY) {
                                    "$condition: ${panel.diagnostics}"
                                }
                            }
                            val neighbor = result.panels.getValue("B")
                            val other = neighbor.pixelsAt(session, meta.hostTimeNs)
                            if (other != null) {
                                val color = Core.mean(other)
                                if (color.`val`[0] > color.`val`[2]) isolated++
                                checkGeometry(neighbor, truth[1])
                            }
                        }
                    }
                }
            }
            println("$condition A shown=$shown/6 expected=${if (covered) 0 else 6}, B correct=$isolated/6")
            if (covered) leaked += shown else dropped += 6 - shown
            dropped += 6 - isolated
        }
    }
    check(flowTimes.isNotEmpty())
    flowTimes.sort()
    println("LK frames=${flowTimes.size} p95_ms=${flowTimes[(flowTimes.size-1)*95/100]/1e6} " +
        "visible quads=${errors.size} max_corner_error_px=${errors.max()}")
    check(leaked == 0 && dropped == 0 && misses == 0 && extras == 0) {
        "covered shown=$leaked visible dropped=$dropped missed detections=$misses extras=$extras"
    }
}

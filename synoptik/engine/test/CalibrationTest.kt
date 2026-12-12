package synoptik.engine

import org.opencv.core.*
import org.opencv.imgproc.Imgproc
import synoptik.contract.ActiveSession
import synoptik.contract.ClockOrigin
import synoptik.contract.FrameMeta
import synoptik.contract.SourceKind
import kotlin.math.*
import kotlin.random.Random

private val source = ActiveSession("lab", "optics", SourceKind.SYNTHETIC)
private fun clock(i: Int, w: Int, h: Int) = FrameMeta(source.sourceId, source.sessionId,
    i.toLong(), i * 40_000_000L, ClockOrigin.HOST_RECEIPT, source.kind, w, h)

private fun stabilize() {
    val rng = Random(31)
    val filter = Stabilizer()
    var rawError = 0.0
    var filteredError = 0.0
    repeat(200) { i ->
        val raw = lcd.map { Point(it.x + rng.nextDouble(-.5, .5), it.y + rng.nextDouble(-.5, .5)) }
        val filtered = filter.update(raw, i * 40_000_000L, 360, 260, 1.0)
        rawError += raw.indices.sumOf { raw[it].distance(lcd[it]).pow(2) }
        filteredError += raw.indices.sumOf { filtered[it].distance(lcd[it]).pow(2) }
    }
    check(filteredError < rawError * .6)
    val moved = lcd.map { Point(it.x + 14, it.y) }
    check(filter.update(moved, 8_000_000_000L, 360, 260, 1.0) == moved)
    filter.reset()
    val shifted = moved.map { Point(it.x + .5, it.y) }
    check(filter.update(shifted, 8_040_000_000L, 360, 260, 1.0) == shifted)
    println("PASS jitter RMS raw=${sqrt(rawError/800)} filtered=${sqrt(filteredError/800)} px, immediate step/reset")
}

private fun calibrationChecks(ref: Mat) = withMats {
    val original = Mat(H, W, CvType.CV_8UC3, Scalar.all(18.0)).temp()
    val q = draw(original, ref, Device(38))
    val sharp = inspect(original, q, OpticalProfile.FM1).quality
    val blurred = Mat().temp()
    Imgproc.GaussianBlur(original, blurred, Size(17.0,17.0), 4.0)
    val soft = inspect(blurred, q, OpticalProfile.FM1).quality
    println("focus sharp=${sharp.edgeSharpness} blurred=${soft.edgeSharpness}")
    check(Advice.CHECK_FOCUS !in sharp.advice && Advice.CHECK_FOCUS in soft.advice)
    val dim = Mat().temp()
    original.convertTo(dim, -1, .2)
    check(Advice.CHECK_LIGHT in inspect(dim, q, OpticalProfile.FM1).quality.advice)
    val white = Mat(H, W, CvType.CV_8UC1, Scalar.all(255.0)).temp()
    check(Advice.CHECK_GLARE in inspect(white, q, OpticalProfile.FM1).quality.advice)
    val tilted = q.map { Point(it.x, it.y * .45) }
    check(Advice.REDUCE_TILT in inspect(original, tilted, OpticalProfile.FM1).quality.advice)
    val border = q.map { Point(it.x - 150, it.y) }
    check(Advice.CENTER in inspect(original, border, OpticalProfile.FM1).quality.advice)
    OpticalEngine(source, ref, calibration).use { engine ->
        val one = engine.process(original, clock(0,W,H)).candidates.single()
        engine.confirm(mapOf("A" to one))
        val single = engine.process(original, clock(1,W,H))
        val framing = checkNotNull(single.framing())
        check(framing.advice == FramingAdvice.MOVE_CLOSER)
        check(single.framing(64)?.advice == FramingAdvice.KEEP)
        val distance = checkNotNull(framing.suggestedDistanceMm(300.0))
        check(distance in 125.0..140.0 && runCatching { framing.suggestedDistanceMm(-1.0) }.isFailure)
        draw(original, ref, Device(510, blue=true))
        val both = engine.process(original, clock(2,W,H), scan=true).candidates.sortedBy { it.quad.tl.x }
        engine.confirm(mapOf("A" to both.first(), "B" to both.last()))
        val pair = engine.process(original, clock(3,W,H))
        check(pair.framing()?.advice == FramingAdvice.INCREASE_RESOLUTION)
        check(checkNotNull(pair.framing()).suggestedDistanceMm(300.0) == null)
        println("PASS quality, estimated distance from 300mm to ${distance}mm, blocked for wide group")
    }
}

private fun relocation(ref: Mat, single: Boolean, second: Boolean) {
    OpticalEngine(source, ref, calibration, singleDevice = single).use { engine ->
        val initial = if (second) listOf(Device(30), Device(525)) else listOf(Device(30))
        scene(ref, *initial.toTypedArray()) { frame, _ ->
            val choices = engine.process(frame, clock(0,W,H)).candidates
            check(choices.size == initial.size)
            engine.confirm(mapOf("A" to choices.minBy { it.quad.tl.x }))
        }
        scene(ref) { frame, _ ->
            val lost = engine.process(frame, clock(1,W,H), scan=true)
            check(lost.framing() == null)
        }
        scene(ref, Device(180)) { frame, _ ->
            for (i in 2..3) {
                val meta = clock(i,W,H)
                val result = engine.process(frame, meta, scan=true)
                val a = result.panels.getValue("A")
                val recovered = i == 3 && single && !second
                check((a.pixelsAt(source, meta.hostTimeNs) != null) == recovered)
                if (recovered) check(a.diagnostics.quad == a.diagnostics.renderQuad)
                if (second) check("A" in result.needsConfirmation)
            }
        }
    }
}

private fun wideProfile(ref: Mat) = withMats {
    val board = ref.clone().temp()
    val q = listOf(Point(84.0,98.0), Point(275.0,98.0), Point(275.0,161.0), Point(84.0,161.0))
    Imgproc.rectangle(board, Point(68.0,83.0), Point(291.0,176.0), Scalar.all(10.0), -1)
    Imgproc.rectangle(board, q[0], q[2], Scalar.all(210.0), -1)
    for (x in 100..260 step 18) Imgproc.line(board, Point(x.toDouble(),107.0),
        Point(x.toDouble(),151.0), Scalar.all(30.0), 5)
    check(runCatching { OpticalProfile("bad", 4000, 100) }.isFailure)
    check(runCatching { OpticalProfile("", 100, 100) }.isFailure)
    val wide = OpticalProfile("wide-lab", 192, 64)
    val frame = Mat().temp()
    Imgproc.cvtColor(board, frame, Imgproc.COLOR_BGR2GRAY)
    OpticalEngine(source, board, q.normalized(360,260), profile=wide).use { engine ->
        val pick = engine.process(frame, clock(0,360,260)).candidates.single()
        check(pick.profileId == wide.id)
        engine.confirm(mapOf("wide" to pick))
        val meta = clock(1,360,260)
        val p = engine.process(frame,meta).panels.getValue("wide")
        val crop = checkNotNull(p.pixelsAt(source, meta.hostTimeNs)) { p.diagnostics }
        check(crop.cols() == 192 && crop.rows() == 64 && crop.channels() == 1)
    }
    println("PASS generic 3:1 template and grayscale output")
}

private fun highResolution(ref: Mat) = withMats {
    val w = 3840
    val h = 2160
    val frame = Mat(h, w, CvType.CV_8UC3, Scalar.all(22.0)).temp()
    val rgba = Mat().temp()
    val truth = listOf(draw(frame, ref, Device(180, 400, 3.0, 12)),
        draw(frame, ref, Device(2050, 800, 3.6, -9, blue=true)))
    Imgproc.cvtColor(frame, rgba, Imgproc.COLOR_BGR2RGBA)
    val analysis = Mat().temp()
    analysisFrame(rgba, analysis)
    check(analysis.cols() == 1440 && analysis.rows() == 810)
    OpticalEngine(source, ref, calibration).use { engine ->
        val candidates = engine.process(rgba, clock(0,w,h)).candidates.sortedBy { it.quad.tl.x }
        check(candidates.size == 2) { "4K candidates: $candidates" }
        engine.confirm(mapOf("A" to candidates[0], "B" to candidates[1]))
        repeat(4) { i ->
            val meta = clock(i+1,w,h)
            val result = engine.process(rgba, meta)
            check(!result.scanned)
            for ((j,id) in listOf("A","B").withIndex()) {
                val panel = result.panels.getValue(id)
                val crop = checkNotNull(panel.pixelsAt(source, meta.hostTimeNs))
                check(crop.channels() == 4 && panel.diagnostics.issue == null)
                val rendered = checkNotNull(panel.diagnostics.renderQuad).pixels(w,h)
                check(iou(rendered, truth[j]) > .95)
                val expected = Mat().temp()
                warp(rgba, rendered, 240, 240, expected)
                check(Core.norm(crop, expected, Core.NORM_INF) == 0.0)
            }
        }
    }
    println("PASS two RGBA 4K panels, 1440x810 analysis, full-resolution crops")
}

internal fun opticsTests(ref: Mat) {
    stabilize()
    calibrationChecks(ref)
    relocation(ref, single=false, second=false)
    relocation(ref, single=true, second=false)
    relocation(ref, single=true, second=true)
    println("PASS relocation, opt-in and ambiguity guards")
    wideProfile(ref)
    highResolution(ref)
}

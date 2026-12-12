package synoptik.engine

import org.opencv.core.Core
import org.opencv.core.Mat
import synoptik.contract.*
import kotlin.random.Random

private val session = ActiveSession("test", "one", SourceKind.SYNTHETIC)
private fun meta(seq: Int) = FrameMeta(session.sourceId, session.sessionId, seq.toLong(),
    seq * 100_000_000L, ClockOrigin.HOST_RECEIPT, session.kind, W, H)

private fun Panel.assertCurrent(blue: Boolean) {
    val now = observation.frame.hostTimeNs
    val pixels = checkNotNull(pixelsAt(session, now)) { observation }
    check(pixels.rows() == 240 && pixels.cols() == 240)
    val color = Core.mean(pixels)
    check(if (blue) color.`val`[0] > color.`val`[2]+100 else color.`val`[2] > color.`val`[0]+100)
    check(!presentation(observation, session, now).live)
    check(pixelsAt(session, now + 500_000_000L) == null)
    check(pixelsAt(null, now) == null)
    check(pixelsAt(session.copy(sessionId = "two"), now) == null)
}

private fun Panel.assertHidden() {
    check(observation.state == State.LOST && !observation.pixelsReady)
    check(pixelsAt(session, observation.frame.hostTimeNs) == null)
}

private fun tracking(ref: Mat) = OpticalEngine(session, ref, calibration).use { engine ->
    val a = Device(38)
    val b = Device(515, blue = true, tilt = -7)
    var seq = 0
    fun step(left: Device, right: Device, inspect: (Result) -> Unit) {
        scene(ref, left.copy(page = seq), right.copy(page = seq+4)) { frame, _ ->
            val clock = meta(seq++)
            engine.process(frame, clock).use(inspect)
            check(runCatching { engine.process(frame, clock) }.isFailure)
            check(runCatching { engine.process(frame, meta(seq).copy(sessionId = "old")) }.isFailure)
        }
    }
    fun select(r: Result) {
        check(r.candidates.size == 2) { r.candidates }
        val ordered = r.candidates.sortedBy { it.quad.tl.x }
        check(runCatching { engine.confirm(mapOf("A" to ordered[0], "B" to ordered[0])) }.isFailure)
        engine.confirm(mapOf("A" to ordered[0], "B" to ordered[1]))
    }
    step(a,b) { check(it.panels.isEmpty()); select(it) }
    step(a.copy(x=41),b) {
        check(!it.scanned) { "Expected LK" }
        it.panels.getValue("A").assertCurrent(false)
        it.panels.getValue("B").assertCurrent(true)
    }
    for (cover in listOf(Cover.LCD, Cover.DARK, Cover.GLARE, Cover.HALF)) {
        step(a.copy(cover=cover), b) {
            it.panels.getValue("A").assertHidden()
            if (cover == Cover.LCD) check(it.panels.getValue("A").diagnostics.issue == PanelIssue.LCD_CONTRAST)
            it.panels.getValue("B").assertCurrent(true)
        }
    }
    repeat(30) {
        step(a.copy(cover=Cover.BODY), b) {
            it.panels.getValue("A").assertHidden()
            val info = it.panels.getValue("A").diagnostics
            check(info.issue == PanelIssue.HOUSING_LOST && info.quad == null && info.samplingMinPx == null)
            it.panels.getValue("B").assertCurrent(true)
        }
    }
    var recovered = false
    for (tick in 0..3) {
        step(a.copy(x=72),b) {
            it.panels.getValue("B").assertCurrent(true)
            val left = it.panels.getValue("A")
            if (left.observation.pixelsReady) {
                left.assertCurrent(false)
                println("A recovered after ${tick*100} ms of simulated time")
                recovered = true
            } else left.assertHidden()
        }
        if (recovered) break
    }
    check(recovered)
    step(a.copy(cover=Cover.BODY), b.copy(cover=Cover.BODY)) {
        check(it.needsConfirmation == setOf("A","B"))
        it.panels.values.forEach { p -> p.assertHidden() }
    }
    repeat(3) { tick ->
        step(a.copy(blue=true), b.copy(blue=false)) {
            it.panels.values.forEach { p -> p.assertHidden() }
            if (tick == 2) select(it)
        }
    }
    step(a.copy(blue=true), b.copy(blue=false)) {
        it.panels.getValue("A").assertCurrent(true)
        it.panels.getValue("B").assertCurrent(false)
    }
    scene(ref, a, b) { frame, _ ->
        val prev = meta(seq - 1)
        val gap = meta(seq).copy(hostTimeNs = prev.hostTimeNs + 500_000_000L)
        engine.process(frame, gap).use { result ->
            check(result.needsConfirmation == setOf("A", "B"))
            result.panels.values.forEach {
                it.assertHidden()
                check(it.diagnostics.issue == PanelIssue.IDENTITY_AMBIGUOUS && it.diagnostics.quad == null)
            }
        }
    }
    println("PASS LK, current pixels, isolation, LCD masks, 3 s loss, recovery, ambiguous swap, freshness and session")
}

private fun benchmark(ref: Mat, method: Features, count: Int) = withMats {
    val other = housing(521).temp()
    val rng = Random(31)
    var expected = 0
    var correct = 0
    var extras = 0
    var negatives = 0
    val timings = mutableListOf<Long>()
    val overlaps = mutableListOf<Double>()
    OpticalEngine(session, ref, calibration, method).use { engine ->
        repeat(count) { i ->
            fun device(x: Int) = Device(x + rng.nextInt(20), rng.nextInt(32,75),
                rng.nextDouble(.63,1.14), rng.nextInt(-20,25), x > 400, page=i)
            val negative = i % 5 == 0
            val devices = when (i % 5) {
                0 -> if (i % 10 == 0) listOf(device(52)) else emptyList()
                1, 2 -> listOf(device(22))
                else -> listOf(device(22), device(482))
            }
            scene(if (negative) other else ref, *devices.toTypedArray()) { frame, truth ->
                if (negative) negatives++
                if (i % 3 == 1) frame.convertTo(frame, -1, .77, 12.0)
                val before = frame.clone().temp()
                val start = System.nanoTime()
                engine.process(frame, meta(i), scan=true).use { result ->
                    timings.add((System.nanoTime() - start) / 1_000_000)
                    check(Core.norm(frame, before, Core.NORM_INF) == 0.0)
                    before.release()
                    val found = result.candidates.map { it.quad.pixels(W,H) }.toMutableList()
                    if (!negative) for (q in truth) {
                        expected++
                        val best = found.maxByOrNull { iou(q,it) }
                        val overlap = best?.let { iou(q,it) } ?: 0.0
                        overlaps.add(overlap)
                        if (best != null && overlap >= .8) {
                            correct++
                            found.remove(best)
                        }
                    }
                    extras += found.size
                    if (found.isNotEmpty()) println("extra frame=$i count=${found.size}")
                }
            }
        }
    }
    timings.sort()
    println("$method frames=$count negatives=$negatives IoU>=0.8=$correct/$expected extra=$extras " +
        "minIoU=${overlaps.min()} scan_ms_p50=${timings[count/2]} p95=${timings[(count-1)*95/100]}")
    check(correct >= expected * .95 && extras == 0)
}

private fun guards(ref: Mat) = withMats {
    val replay = session.copy(kind = SourceKind.REPLAY)
    val mask = Mat(ref.size(), org.opencv.core.CvType.CV_8U, org.opencv.core.Scalar.all(255.0)).temp()
    val engine = OpticalEngine(replay, ref, calibration, housingMask = mask)
    val clock = meta(9).copy(kind = replay.kind)
    scene(ref, Device(51)) { frame, _ ->
        val scan = engine.process(frame, clock)
        val choice = scan.candidates.single()
        engine.confirm(mapOf("LCD" to choice))
        val next = clock.copy(sequence = 10, hostTimeNs = clock.hostTimeNs + 10_000_000L)
        val result = engine.process(frame, next)
        val panel = result.panels.getValue("LCD")
        check(!presentation(panel.observation, replay, next.hostTimeNs).live)
        check(panel.pixelsAt(replay, next.hostTimeNs) != null)
        check(panel.pixelsAt(replay, next.hostTimeNs - 1) == null)
        check(runCatching { engine.confirm(mapOf("LCD" to choice)) }.isFailure)
        check(runCatching { engine.process(frame, clock) }.isFailure)
        check(runCatching { engine.process(frame, next.copy(sequence = 11, hostTimeNs = 0)) }.isFailure)
        scene(ref) { blank, _ ->
            val lost = engine.process(blank, next.copy(sequence = 11))
            lost.panels.getValue("LCD").assertHidden()
            check(panel.pixelsAt(replay, next.hostTimeNs) == null)
        }
        engine.close()
        check(runCatching { engine.process(frame, next.copy(sequence = 12)) }.isFailure)
    }
    check(!validScreen(lcd.reversed(), W, H))
    check(!validScreen(lcd, 100, 100))
    check(!validScreen(List(4) { lcd[0] }, W, H))
    mask.setTo(org.opencv.core.Scalar.all(0.0))
    check(runCatching { OpticalEngine(replay, ref, calibration, housingMask = mask) }.isFailure)
    println("PASS replay, obsolete selection, sequence 10->9, clock, buffer invalidation, geometry, mask")
}

fun main() = withMats {
    nu.pattern.OpenCV.loadLocally()
    Core.setNumThreads(2)
    Core.setRNGSeed(31)
    println("OpenCV ${Core.VERSION}")
    val ref = housing().temp()
    continuityTests(ref)
    genericTests(ref)
    guards(ref)
    tracking(ref)
    stress(ref)
    opticsTests(ref)
    simulatedClock()
    for (method in Features.values()) benchmark(ref, method, 100)
    endurance(ref, System.getenv("SYNOPTIK_ENDURANCE_FRAMES")?.toInt() ?: 5000)
}

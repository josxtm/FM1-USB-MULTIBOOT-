package synoptik.engine

import org.opencv.core.*
import synoptik.contract.ActiveSession
import synoptik.contract.ClockOrigin
import synoptik.contract.FrameMeta
import synoptik.contract.SourceKind
import java.io.File
import kotlin.math.*

// Linux-only telemetry for the desktop harness, never required by the engine.
private fun residentKiB(): Long? = runCatching {
    File("/proc/self/status").useLines { lines ->
        lines.first { it.startsWith("VmRSS:") }.substringAfter(':').trim().substringBefore(' ').toLong()
    }
}.getOrNull()

// Exercise four hours of timestamps at 25 Hz without claiming four hours of image processing.
internal fun simulatedClock() {
    val schedule = ScanCadence()
    var scans = 0
    var last = 0L
    var fixed = 0
    var lastFixed = -1L
    repeat(360_000) { i ->
        val now = i * 40_000_000L
        if (lastFixed < 0 || now - lastFixed >= 250_000_000L) {
            lastFixed = now
            fixed++
        }
        check(now - last <= 1_000_000_000L)
        val scan = schedule.due(now)
        if (scan) {
            scans++
            last = now
        }
        schedule.record(now, scan, stable = true)
    }
    check(scans < fixed / 2)
    schedule.record(last + 200_000_000L, false, stable = false)
    check(schedule.due(last + 250_000_000L))
    println("PASS 360000 simulated clock ticks adaptive_scans=$scans fixed_scans=$fixed")
}

private fun page(w: Int, h: Int, ref: Mat, i: Int): Pair<Mat, List<List<Point>>> {
    val frame = Mat(h, w, CvType.CV_8UC3, Scalar.all(18.0))
    val truth = listOf(
        draw(frame, ref, Device(24, 43, .73, 8, page=i)),
        draw(frame, ref, Device(351, 44, .73, 5, blue=true, page=i+3))
    )
    return frame to truth
}

// Reuse a finite input ring like a camera. Every frame contains different digits.
internal fun endurance(ref: Mat, frames: Int) = withMats {
    require(frames in 100..1_000_000)
    val session = ActiveSession("endurance", "one", SourceKind.SYNTHETIC)
    val w = 640
    val h = 280
    val pages = List(10) { page(w, h, ref, it).also { pair -> pair.first.temp() } }
    fun meta(i: Int) = FrameMeta(session.sourceId, session.sessionId, i.toLong(), i * 40_000_000L,
        ClockOrigin.HOST_RECEIPT, session.kind, w, h)
    var scans = 0
    var worst = 0.0
    val times = LongArray(frames)
    val rss = mutableListOf<Long>()
    val previousPixels = List(2) { Mat().temp() }
    val started = System.nanoTime()
    OpticalEngine(session, ref, calibration).use { engine ->
        val initial = engine.process(pages.first().first, meta(0)).candidates.sortedBy { it.quad.tl.x }
        check(initial.size == 2)
        val ids = listOf("A", "B")
        engine.confirm(ids.zip(initial).toMap())
        for (i in 1..frames) {
            val (frame, truth) = pages[i % pages.size]
            val clock = meta(i)
            val start = System.nanoTime()
            val result = engine.process(frame, clock)
            times[i-1] = System.nanoTime() - start
            if (result.scanned) scans++
            result.use {
                for ((j, id) in ids.withIndex()) {
                    val panel = result.panels.getValue(id)
                    val pixels = checkNotNull(panel.pixelsAt(session, clock.hostTimeNs)) { "lost $id at $i" }
                    if (i > 1) check(Core.norm(pixels, previousPixels[j], Core.NORM_L1) > 10000) {
                        "unchanged pixels for $id at $i"
                    }
                    pixels.copyTo(previousPixels[j])
                    val color = Core.mean(pixels)
                    check(if (j == 0) color.`val`[2] > color.`val`[0] else color.`val`[0] > color.`val`[2])
                    val corners = checkNotNull(panel.diagnostics.renderQuad).pixels(w, h)
                    worst = max(worst, corners.indices.maxOf { k -> corners[k].distance(truth[j][k]) })
                }
            }
            check(result.panels.values.all { it.pixelsAt(session, clock.hostTimeNs) == null })
            if (i % (frames/10) == 0) {
                residentKiB()?.let { rss.add(it) }
                println("endurance frames=$i scans=$scans maxErrorPx=$worst rssKiB=${rss.lastOrNull()}")
            }
        }
    }
    val seconds = (System.nanoTime() - started) / 1e9
    times.sort()
    check(worst < 2 && scans in 1..frames/10)
    println("PASS frames=$frames wall_s=$seconds scans=$scans maxErrorPx=$worst " +
        "process_ms_p50=${times[frames/2]/1e6} p95=${times[(frames-1)*95/100]/1e6} rssKiB=$rss")
}

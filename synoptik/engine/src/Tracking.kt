package synoptik.engine

import org.opencv.core.Mat
import org.opencv.core.Point
import org.opencv.core.Size
import org.opencv.imgproc.Imgproc
import kotlin.math.*

// Only the analysis frame is downsampled. Keep the pixel-center convention of resize.
internal fun analysisFrame(frame: Mat, out: Mat) = withMats {
    val scale = 1440.0 / max(frame.cols(), frame.rows())
    if (scale >= 1) gray(frame, out)
    else {
        val reduced = Mat().temp()
        val target = Size(round(frame.cols()*scale), round(frame.rows()*scale))
        require(target.width >= 2 && target.height >= 2)
        Imgproc.resize(frame, reduced, target, 0.0, 0.0, Imgproc.INTER_AREA)
        gray(reduced, out)
    }
}

internal fun List<Point>.originalCorners(analysis: Mat, original: Mat): List<Point> {
    if (analysis.cols() == original.cols() && analysis.rows() == original.rows()) return this
    val sx = original.cols().toDouble() / analysis.cols()
    val sy = original.rows().toDouble() / analysis.rows()
    return map { Point((it.x + .5)*sx - .5, (it.y + .5)*sy - .5) }
}

// Never retain or blend image pixels. Reset the estimator after a break in visibility.
internal class Stabilizer {
    private var last: List<Point>? = null
    private var time = 0L

    fun reset() { last = null }

    fun update(raw: List<Point>, now: Long, w: Int, h: Int, aspect: Double): List<Point> {
        val prev = last
        val dt = now - time
        time = now
        val result = if (prev == null || dt !in 1..160_000_000L) raw else {
            val motion = raw.indices.maxOf { raw[it].distance(prev[it]) }
            val threshold = (raw.sides().min() * .015).coerceIn(1.0, 4.0)
            val alpha = max(1 - exp(-dt / 90_000_000.0), (motion / threshold).pow(2))
            if (alpha >= 1) raw else {
                val smooth = raw.indices.map { i ->
                    Point(prev[i].x + alpha*(raw[i].x-prev[i].x), prev[i].y + alpha*(raw[i].y-prev[i].y))
                }
                if (validScreen(smooth, w, h, aspect)) smooth else raw
            }
        }
        last = result
        return result
    }
}

// Raise the interval only after uninterrupted low-motion optical tracking.
// Missing panels keep the 250 ms cadence. Failed flow always scans immediately.
internal class ScanCadence {
    private var stableFrames = 0
    private var lastScanNs = -1L
    fun due(now: Long): Boolean {
        val interval = when {
            stableFrames >= 24 -> 1_000_000_000L
            stableFrames >= 8 -> 500_000_000L
            else -> 250_000_000L
        }
        return lastScanNs < 0 || now - lastScanNs >= interval
    }
    fun record(now: Long, scanned: Boolean, stable: Boolean) {
        if (scanned) lastScanNs = now
        stableFrames = if (stable) min(24, stableFrames + 1) else 0
    }
}

internal class Track(var last: Hit) {
    var missing = false
    var locked = false
    val stabilizer = Stabilizer()
    private var pending: Hit? = null
    private var pendingNs = 0L

    fun compatible(hit: Hit, origin: Hit = last, radius: Double = .8): Boolean {
        val scale = origin.q.sides().min()
        return hit.q.sides().min() / scale in .65..1.55 &&
            origin.q.indices.all { origin.q[it].distance(hit.q[it]) < radius * scale }
    }

    // Only available when the caller can guarantee a single instrument. Require
    // two independent scans, never expand the association radius for a group.
    fun relocated(hit: Hit?, now: Long): Boolean {
        val prior = pending
        pending = null
        if (hit == null || !compatible(hit, radius = 3.0)) return false
        if (prior != null && now - pendingNs in 1..500_000_000L &&
            compatible(hit, prior, .2)) return true
        pending = hit
        pendingNs = now
        return false
    }
}

package synoptik.engine

import org.opencv.core.*
import org.opencv.imgproc.Imgproc
import synoptik.contract.Quad
import synoptik.contract.Point as UnitPoint
import kotlin.math.*

// JNI Mats own native memory. A scope releases all temporaries even on early rejection.
internal class Mats {
    private val owned = mutableListOf<Mat>()
    fun <T : Mat> T.temp(): T = apply { owned.add(this) }
    fun release() = owned.asReversed().forEach { it.release() }
}

internal inline fun <T> withMats(block: Mats.() -> T): T {
    val scope = Mats()
    return try { scope.block() } finally { scope.release() }
}

internal fun gray(image: Mat, out: Mat) {
    require(image.depth() == CvType.CV_8U && min(image.rows(), image.cols()) >= 2)
    when (image.channels()) {
        1 -> image.copyTo(out)
        3 -> Imgproc.cvtColor(image, out, Imgproc.COLOR_BGR2GRAY)
        4 -> Imgproc.cvtColor(image, out, Imgproc.COLOR_RGBA2GRAY)
        else -> error("Expected gray, BGR or RGBA")
    }
}

internal fun Quad.pixels(w: Int, h: Int) = listOf(tl, tr, br, bl).map {
    Point(it.x * (w - 1), it.y * (h - 1))
}

internal fun List<Point>.normalized(w: Int, h: Int): Quad {
    val p = map { UnitPoint(it.x / (w - 1), it.y / (h - 1)) }
    return Quad(p[0], p[1], p[2], p[3])
}

internal fun Point.distance(b: Point) = hypot(x - b.x, y - b.y)
internal fun List<Point>.center() = Point(sumOf { it.x } / size, sumOf { it.y } / size)
internal fun List<Point>.sides() = indices.map { get(it).distance(get((it + 1) % size)) }

internal fun project(points: List<Point>, h: Mat): List<Point> = withMats {
    val result = MatOfPoint2f().temp()
    Core.perspectiveTransform(MatOfPoint2f(*points.toTypedArray()).temp(), result, h)
    result.toList()
}

internal fun validScreen(q: List<Point>, w: Int, h: Int, aspect: Double = 1.0): Boolean {
    if (q.size != 4 || q.any { it.x !in 0.0..w-1.0 || it.y !in 0.0..h-1.0 }) return false
    val sides = q.sides()
    val corrected = sides.mapIndexed { i, length -> if (i % 2 == 0) length / aspect else length }
    if (sides.min() < 24 || corrected.max() > 3 * corrected.min()) return false
    // Physical winding, reject reflections and collapsed angles even in rotated views.
    return q.indices.all { i ->
        val a = q[i]
        val b = q[(i + 1) % 4]
        val c = q[(i + 2) % 4]
        (b.x-a.x)*(c.y-b.y) - (b.y-a.y)*(c.x-b.x) > .25 * a.distance(b) * b.distance(c)
    }
}

internal fun iou(a: List<Point>, b: List<Point>): Double = withMats {
    val first = MatOfPoint2f(*a.toTypedArray()).temp()
    val second = MatOfPoint2f(*b.toTypedArray()).temp()
    val overlap = Imgproc.intersectConvexConvex(first, second, Mat().temp()).toDouble()
    overlap / (Imgproc.contourArea(first) + Imgproc.contourArea(second) - overlap)
}

internal fun warp(frame: Mat, q: List<Point>, width: Int, height: Int, out: Mat, margin: Int = 0) = withMats {
    val lo = margin.toDouble()
    val right = width - 1.0 - lo
    val bottom = height - 1.0 - lo
    val h = Imgproc.getPerspectiveTransform(
        MatOfPoint2f(*q.toTypedArray()).temp(),
        MatOfPoint2f(Point(lo,lo), Point(right,lo), Point(right,bottom), Point(lo,bottom)).temp()
    ).temp()
    Imgproc.warpPerspective(frame, out, h, Size(width.toDouble(), height.toDouble()))
}

// A textured cover can produce large gradients at arbitrary locations. Require
// at least 32 of 52 samples to agree on both offset and polarity on each side.
private inline fun coherentEdge(crossSection: (Int, Int) -> Int): Boolean {
    for (offset in -4..4) {
        var rising = 0
        var falling = 0
        for (i in 14..65) {
            val delta = crossSection(i, offset + 2) - crossSection(i, offset - 2)
            if (delta >= 25) rising++
            if (delta <= -25) falling++
        }
        if (max(rising, falling) >= 32) return true
    }
    return false
}

internal data class Inspection(val issue: PanelIssue?, val quality: OpticalQuality)

internal fun inspect(frame: Mat, q: List<Point>, profile: OpticalProfile): Inspection =
    inspectTile(frame, q) { issue, pixels ->
        Inspection(issue, quality(pixels, q, frame.cols(), frame.rows(), profile))
    }

internal fun hasVisibleScreen(frame: Mat, q: List<Point>): Boolean =
    inspectTile(frame, q) { issue, _ -> issue == null }

private fun <T> inspectTile(frame: Mat, q: List<Point>, result: (PanelIssue?, ByteArray) -> T): T = withMats {
    val crop = Mat().temp()
    warp(frame, q, 80, 80, crop, margin = 8)
    val tile = if (frame.channels() == 1) crop else Mat().temp().also { gray(crop, it) }
    val pixels = ByteArray(80 * 80)
    tile.get(0, 0, pixels)
    fun at(x: Int, y: Int) = pixels[y * 80 + x].toInt() and 255
    if (!coherentEdge { i, d -> at(8 + d, i) } ||
        !coherentEdge { i, d -> at(i, 8 + d) } ||
        !coherentEdge { i, d -> at(71 - d, i) } ||
        !coherentEdge { i, d -> at(i, 71 - d) }) return result(PanelIssue.LCD_BOUNDARY, pixels)
    // Require contrast in several quadrants. Uniform glare/off/cover fails closed.
    var textured = 0
    for (x in listOf(14, 40)) for (y in listOf(14, 40)) {
        val std = MatOfDouble().temp()
        Core.meanStdDev(tile.submat(y, y+26, x, x+26).temp(), MatOfDouble().temp(), std)
        if (std.toArray()[0] >= 10) textured++
    }
    result(if (textured >= 3) null else PanelIssue.LCD_CONTRAST, pixels)
}

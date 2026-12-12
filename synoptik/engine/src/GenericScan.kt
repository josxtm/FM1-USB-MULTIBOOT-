package synoptik.engine

import org.opencv.core.*
import org.opencv.imgproc.Imgproc
import synoptik.contract.ActiveSession
import synoptik.contract.FrameMeta
import synoptik.contract.Point as UnitPoint
import java.io.Closeable
import java.util.Collections
import kotlin.math.abs

/** Geometric suggestion only. Clockwise from the upper edge in the image.
 * Physical orientation and device type are unknown until calibration. */
class ScreenProposal internal constructor(points: List<UnitPoint>, val samplingMinPx: Double) {
    val corners: List<UnitPoint> = Collections.unmodifiableList(points)
}

/** A single frozen scan. Use on the analysis thread and close after selection. */
class GenericScan private constructor(
    val frame: FrameMeta,
    private val reference: Mat,
    private val regions: Map<ScreenProposal, List<Point>>
) : Closeable {
    val proposals: List<ScreenProposal> = regions.keys.toList()

    /**
     * Supply the confirmed profile and index of the physical top-left corner.
     * The returned engine owns its descriptors and still requires a new
     * detection and a separate display assignment before it can return pixels.
     */
    fun calibrate(
        selected: ScreenProposal,
        topLeftIndex: Int,
        profile: OpticalProfile,
        method: Features = Features.AKAZE
    ): OpticalEngine = withMats {
        check(!reference.empty()) { "Scan closed" }
        require(topLeftIndex in 0..3)
        val q = requireNotNull(regions[selected]) { "Select a proposal from this scan" }
        val ordered = List(4) { q[(it + topLeftIndex) % 4] }
        val mask = Mat.zeros(reference.size(), CvType.CV_8U).temp()
        // Local static housing only. Exclude the other proposed displays;
        // Detector also masks the selected LCD and its immediate surround.
        fun paint(points: List<Point>, factor: Double, value: Double) {
            val center = points.center()
            val polygon = points.map {
                Point(center.x + factor*(it.x-center.x), center.y + factor*(it.y-center.y))
            }
            Imgproc.fillConvexPoly(mask, MatOfPoint(*polygon.toTypedArray()).temp(), Scalar(value))
        }
        paint(q, 3.0, 255.0)
        for ((proposal, other) in regions) if (proposal !== selected) paint(other, 1.5, 0.0)
        OpticalEngine(ActiveSession(frame.sourceId, frame.sessionId, frame.kind), reference,
            ordered.normalized(reference.cols(), reference.rows()), method, mask, profile).also { it.beginAfter(frame) }
    }

    override fun close() = reference.release()

    companion object {
        /** Borrow the original only for the duration of this call. No network or storage. */
        fun discover(image: Mat, meta: FrameMeta): GenericScan {
            require(image.cols() == meta.width && image.rows() == meta.height)
            val mono = Mat()
            try {
                analysisFrame(image, mono)
                val regions = findScreens(mono).associateBy { q ->
                    val raw = q.originalCorners(mono, image)
                    val points = raw.map { UnitPoint(it.x / (meta.width-1), it.y / (meta.height-1)) }
                    ScreenProposal(points, raw.sides().min())
                }
                return GenericScan(meta, mono, regions)
            } catch (e: Exception) {
                mono.release()
                throw e
            }
        }
    }
}

private data class Outline(val points: List<Point>, val area: Double)

private fun outline(contour: MatOfPoint, w: Int, h: Int): Outline? = withMats {
    val area = Imgproc.contourArea(contour)
    if (area < 24*24) return null
    val curve = MatOfPoint2f(*contour.toArray()).temp()
    val poly = MatOfPoint2f().temp()
    Imgproc.approxPolyDP(curve, poly, .02 * Imgproc.arcLength(curve, true), true)
    if (poly.rows() != 4) return null
    val signed = Imgproc.contourArea(poly, true)
    if (abs(abs(signed) - area) > area * .12) return null
    val p = if (signed > 0) poly.toList() else poly.toList().reversed()
    // A clipped edge or the image border cannot establish a full LCD outline.
    if (p.any { it.x < 3 || it.y < 3 || it.x >= w-3 || it.y >= h-3 }) return null
    val start = p.indices.minBy { p[it].y + p[(it+1)%4].y }
    val q = List(4) { p[(start+it)%4] }
    val edges = q.sides()
    val aspect = (edges[0] + edges[2]) / (edges[1] + edges[3])
    if (aspect !in 1.0/6..6.0 || !validScreen(q, w, h, aspect)) return null
    Outline(q, area)
}

private fun findScreens(mono: Mat): List<List<Point>> = withMats {
    val blurred = Mat().temp()
    val edges = Mat().temp()
    Imgproc.GaussianBlur(mono, blurred, Size(5.0, 5.0), 1.0)
    Imgproc.Canny(blurred, edges, 25.0, 75.0)
    val contours = mutableListOf<MatOfPoint>()
    val outlines = try {
        // RETR_LIST retains displays nested in large equipment or tabletop contours.
        Imgproc.findContours(edges, contours, Mat().temp(), Imgproc.RETR_LIST, Imgproc.CHAIN_APPROX_SIMPLE)
        contours.mapNotNull { outline(it, mono.cols(), mono.rows()) }
    } finally {
        contours.forEach { it.release() }
    }
    val accepted = mutableListOf<List<Point>>()
    for ((q, _) in outlines.sortedByDescending { it.area }.take(64)) {
        if (accepted.any { iou(q, it) > .35 }) continue
        if (!hasVisibleScreen(mono, q)) continue
        accepted.add(q)
        if (accepted.size == 8) break
    }
    accepted
}

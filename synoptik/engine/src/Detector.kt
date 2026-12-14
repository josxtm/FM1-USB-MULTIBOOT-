package synoptik.engine

import org.opencv.calib3d.Calib3d
import org.opencv.core.*
import org.opencv.features2d.*
import org.opencv.imgproc.Imgproc
import org.opencv.video.Video
import synoptik.contract.Quad
import java.io.Closeable
import kotlin.math.*

enum class Features { SIFT, ORB, AKAZE }

internal data class Pairing(val ref: Point, val scene: Point)
internal data class Hit(val q: List<Point>, val anchors: List<Pairing>, val score: Double)

/** Calibrated housing in reference pixels. Mutable, confined to one analysis thread. */
internal class Detector private constructor(
    private val method: Features, private val aspect: Double, private val screen: List<Point>
) : Closeable {
    private val extractor: Feature2D = when (method) {
        Features.SIFT -> SIFT.create(2400)
        Features.ORB -> ORB.create(2800)
        Features.AKAZE -> AKAZE.create()
    }
    private val matcher = BFMatcher.create(extractor.defaultNorm(), false)
    private val descriptors = Mat()
    private var points = emptyList<Point>()

    constructor(saved: Reference) : this(saved.method, saved.profile.aspect, saved.screen) {
        try {
            saved.populate(descriptors, extractor.descriptorType(), extractor.descriptorSize())
            points = saved.points
        } catch (e: Exception) {
            close()
            throw e
        }
    }

    fun export(profile: OpticalProfile) = Reference.encode(profile, method, screen, points, descriptors)

    constructor(reference: Mat, lcd: Quad, method: Features, mask: Mat?, aspect: Double) :
        this(method, aspect, lcd.pixels(reference.cols(), reference.rows())) {
        try {
            points = withMats {
                val mono = Mat().temp()
                gray(reference, mono)
                require(validScreen(screen, mono.cols(), mono.rows(), aspect))
                val allowed = Mat(mono.size(), CvType.CV_8U, Scalar(255.0)).temp()
                if (mask != null) {
                    require(mask.size() == mono.size() && mask.type() == CvType.CV_8UC1)
                    mask.copyTo(allowed)
                }
                val center = screen.center()
                val exclusion = screen.map {
                    Point(center.x + 1.3*(it.x-center.x), center.y + 1.3*(it.y-center.y))
                }
                Imgproc.fillConvexPoly(allowed, MatOfPoint(*exclusion.toTypedArray()).temp(), Scalar(0.0))
                val keys = MatOfKeyPoint().temp()
                extractor.detectAndCompute(mono, allowed, keys, descriptors)
                require(keys.rows() >= MIN) { "Insufficient static housing detail" }
                keys.toList().map { it.pt }
            }
        } catch (e: Exception) {
            close()
            throw e
        }
    }

    override fun close() {
        descriptors.release()
        extractor.clear()
        matcher.clear()
    }

    private fun matches(image: Mat, width: Int): List<Pairing> = withMats {
        val level = Mat().temp()
        val scale = width.toDouble() / image.cols()
        Imgproc.resize(image, level, Size(), scale, scale, Imgproc.INTER_AREA)
        val keys = MatOfKeyPoint().temp()
        val desc = Mat().temp()
        extractor.detectAndCompute(level, Mat().temp(), keys, desc)
        if (desc.empty()) return emptyList()
        val scene = keys.toList()
        // Scene -> reference allows two copies to match the very same descriptor.
        val pairs = mutableListOf<MatOfDMatch>()
        try {
            matcher.knnMatch(desc, descriptors, pairs, 2)
            pairs.mapNotNull { pair ->
                val m = pair.toArray()
                if (m.size < 2 || m[0].distance >= .75 * m[1].distance) return@mapNotNull null
                val point = scene[m[0].queryIdx].pt
                Pairing(points[m[0].trainIdx],
                    Point((point.x+.5)/scale-.5, (point.y+.5)/scale-.5))
            }
        } finally {
            pairs.forEach { it.release() }
        }
    }

    private fun fit(pairs: List<Pairing>, image: Mat, tolerance: Double): List<Pairing> = withMats {
        val keep = Mat().temp()
        val h = Calib3d.findHomography(
            MatOfPoint2f(*pairs.map { it.ref }.toTypedArray()).temp(),
            MatOfPoint2f(*pairs.map { it.scene }.toTypedArray()).temp(),
            Calib3d.RANSAC, tolerance, keep, 3000, .995
        ).temp()
        if (h.empty() || !Core.checkRange(h)) return emptyList()
        val flags = ByteArray(pairs.size)
        keep.get(0, 0, flags)
        pairs.filterIndexed { i, p -> flags[i].toInt() != 0 &&
            p.scene.x in 0.0..image.cols()-1.0 && p.scene.y in 0.0..image.rows()-1.0 }
    }

    private fun verify(inliers: List<Pairing>, total: Int, image: Mat, tolerance: Double): Hit? = withMats {
        val unique = inliers.distinctBy { it.ref }.distinctBy { it.scene }
        if (unique.size < MIN) return null
        val src = MatOfPoint2f(*unique.map { it.ref }.toTypedArray()).temp()
        val dst = MatOfPoint2f(*unique.map { it.scene }.toTypedArray()).temp()
        val h = Calib3d.findHomography(src, dst, 0).temp()
        if (h.empty() || !Core.checkRange(h)) return null
        val q = project(screen, h)
        if (!validScreen(q, image.cols(), image.rows(), aspect)) return null
        val error = project(unique.map { it.ref }, h)
            .mapIndexed { i, p -> p.distance(unique[i].scene) }.sorted()[unique.size/2]
        if (!error.isFinite() || error > tolerance * .7 || error > q.sides().min() * .045) return null
        // Reject extrapolation from one small cluster rather than trusting inlier count alone.
        val hull = MatOfInt().temp()
        Imgproc.convexHull(MatOfPoint(*unique.map { it.ref }.toTypedArray()).temp(), hull)
        val polygon = MatOfPoint2f(*hull.toArray().map { unique[it].ref }.toTypedArray()).temp()
        if (Imgproc.contourArea(polygon) < .6 * Imgproc.contourArea(MatOfPoint2f(*screen.toTypedArray()).temp()) ||
            Imgproc.pointPolygonTest(polygon, screen.center(), true) < -.25 * screen.sides().min()) return null
        val support = inliers.size.toDouble() / total
        if (support < .4) return null
        val score = min(1.0, unique.size / 35.0) * (1 - error/tolerance) * sqrt(support)
        Hit(q, unique, score)
    }

    fun scan(image: Mat): List<Hit> {
        val hits = mutableListOf<Hit>()
        for (width in listOf(min(720, image.cols()), min(1440, image.cols())).distinct()) {
            var remaining = matches(image, width)
            val tolerance = 3.0 * image.cols() / width
            val models = mutableListOf<List<Pairing>>()
            for (attempt in 0 until 6) {
                if (remaining.size < MIN) break
                val inliers = fit(remaining, image, tolerance)
                if (inliers.size < MIN) break
                models.add(inliers)
                remaining = remaining - inliers.toSet()
            }
            // Other copies are not outliers. Charge each model all unexplained votes.
            for (model in models) {
                verify(model, model.size + remaining.size, image, tolerance)?.let { hits.add(it) }
            }
        }
        val result = mutableListOf<Hit>()
        for (hit in hits.sortedByDescending { it.score }) {
            if (result.none { iou(it.q, hit.q) > .35 }) result.add(hit)
        }
        return result
    }

    // One forward/backward pyramid pair for every panel on the source.
    fun flow(before: Mat, image: Mat, tracks: List<Hit>): List<Hit> = withMats {
        if (tracks.isEmpty()) return emptyList()
        val anchors = mutableListOf<Pairing>()
        val ranges = tracks.map { hit ->
            // Descriptor order can be spatial. Sample across the full support.
            val start = anchors.size
            val all = hit.anchors
            val count = min(all.size, 160)
            repeat(count) { anchors.add(all[it * all.size / count]) }
            start until anchors.size
        }
        val old = MatOfPoint2f(*anchors.map { it.scene }.toTypedArray()).temp()
        val next = MatOfPoint2f().temp()
        val back = MatOfPoint2f().temp()
        val forward = MatOfByte().temp()
        val reverse = MatOfByte().temp()
        val err = MatOfFloat().temp()
        Video.calcOpticalFlowPyrLK(before, image, old, next, forward, err)
        val errors = err.toArray()
        Video.calcOpticalFlowPyrLK(image, before, next, back, reverse, err)
        val a = forward.toArray()
        val b = reverse.toArray()
        val check = back.toArray()
        val moved = next.toArray()
        ranges.mapNotNull { range ->
            val good = range.filter {
                a[it].toInt() == 1 && b[it].toInt() == 1 && errors[it] < 22 &&
                    check[it].distance(anchors[it].scene) <= 1.2
            }.map { Pairing(anchors[it].ref, moved[it]) }
            if (good.size < MIN || good.size < range.count() * .5) return@mapNotNull null
            val inliers = fit(good, image, 3.0)
            if (inliers.size < good.size * .6) return@mapNotNull null
            verify(inliers, good.size, image, 3.0)
        }
    }

    companion object { private const val MIN = 12 }
}

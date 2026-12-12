package synoptik.engine

import org.opencv.core.Point
import kotlin.math.*

/** One calibrated housing per engine. Output dimensions define the physical aspect ratio. */
data class OpticalProfile(val id: String, val width: Int, val height: Int) {
    internal val aspect = width.toDouble() / height
    init {
        require(id.isNotBlank() && width in 32..2048 && height in 32..2048)
        require(aspect in 1.0/6..6.0)
    }
    companion object { val FM1 = OpticalProfile("fm1", 240, 240) }
}

enum class Advice { CENTER, REDUCE_TILT, CHECK_FOCUS, CHECK_LIGHT, CHECK_GLARE }
enum class FramingAdvice { KEEP, MOVE_CLOSER, INCREASE_RESOLUTION, WIDEN_VIEW }

/** Scene-dependent indicators, never an identity, exposure or readability guarantee. */
data class OpticalQuality(
    val edgeSharpness: Double,
    val meanLuma: Double,
    val clippedFraction: Double,
    val advice: Set<Advice>
)

/** For a fixed focal length and the same arrangement of panels, centered as a group. */
data class Framing(val requiredScale: Double, val fitsAfterCentering: Boolean) {
    val advice: FramingAdvice get() = when {
        requiredScale <= 1 -> if (fitsAfterCentering) FramingAdvice.KEEP else FramingAdvice.WIDEN_VIEW
        fitsAfterCentering -> FramingAdvice.MOVE_CLOSER
        else -> FramingAdvice.INCREASE_RESOLUTION
    }

    fun suggestedDistanceMm(measuredDistanceMm: Double): Double? {
        require(measuredDistanceMm.isFinite() && measuredDistanceMm > 0)
        return if (fitsAfterCentering) measuredDistanceMm / requiredScale else null
    }
}

/** Estimate framing only for a complete set of currently located displays. */
fun Result.framing(targetMinPx: Int = 240): Framing? {
    require(targetMinPx in 1..8192)
    if (panels.isEmpty()) return null
    val quads = panels.values.map { it.diagnostics.quad ?: return null }
    val points = quads.flatMap { listOf(it.tl, it.tr, it.br, it.bl) }
    val span = max(points.maxOf { it.x } - points.minOf { it.x },
        points.maxOf { it.y } - points.minOf { it.y })
    val measured = panels.values.minOf { requireNotNull(it.diagnostics.samplingMinPx) }
    val scale = max(1.0, targetMinPx / measured)
    return Framing(scale, span * scale <= .90)
}

// Use only the interior of the 80x80 visibility tile. Sharpness is the ratio of
// two spatial difference energies. Normalization reduces dependence on gain.
internal fun quality(tile: ByteArray, q: List<Point>, w: Int, h: Int, profile: OpticalProfile): OpticalQuality {
    fun at(i: Int) = tile[i].toInt() and 255
    var intensity = 0
    var clipped = 0
    var gradient = 0.0
    var curvature = 0.0
    val steps = intArrayOf(1, 80)
    for (y in 14..65) for (x in 14..65) {
        val i = y * 80 + x
        val v = at(i)
        intensity += v
        if (v >= 250) clipped++
        for (step in steps) {
            val a = at(i + step) - v
            val b = at(i - step) - v
            gradient += a*a + b*b
            curvature += (a+b)*(a+b)
        }
    }
    val sharpness = curvature / max(gradient, 1.0)
    val mean = intensity / (52.0 * 52)
    val saturation = clipped / (52.0 * 52)
    val advice = mutableSetOf<Advice>()
    if (q.any { it.x < .05*w || it.x > .95*w || it.y < .05*h || it.y > .95*h }) advice += Advice.CENTER
    val edges = q.sides()
    val corrected = edges.mapIndexed { i, length -> if (i % 2 == 0) length / profile.aspect else length }
    if (corrected.max() > 1.4 * corrected.min()) advice += Advice.REDUCE_TILT
    if (sharpness < .24) advice += Advice.CHECK_FOCUS
    if (mean < 50) advice += Advice.CHECK_LIGHT
    if (saturation > .08) advice += Advice.CHECK_GLARE
    return OpticalQuality(sharpness, mean, saturation, advice)
}

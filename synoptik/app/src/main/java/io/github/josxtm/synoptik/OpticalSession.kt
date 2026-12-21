package io.github.josxtm.synoptik

import android.graphics.Bitmap
import java.io.Closeable
import synoptik.contract.Candidate
import synoptik.contract.Quad

internal interface OpticalSession : Closeable {
    fun process(input: UsbImage, regions: List<ManualRegion>, action: OpticalAction?): OpticalOutput
}

internal sealed interface OpticalAction {
    data class Learn(val image: Bitmap, val region: ManualRegion) : OpticalAction
    data object Scan : OpticalAction
    data class Assign(val targets: Map<String, Candidate>) : OpticalAction
}

internal data class OpticalOutput(
    val panels: List<Rectified> = emptyList(),
    val choices: List<Candidate> = emptyList(),
    val label: String = "",
    val expiresFrom: Long = Long.MAX_VALUE,
)

// The operator confirms positions on a live scan. Never reuse a candidate object
// from an earlier process() call or infer identity from detection order.
internal fun resolve(targets: Map<String, Candidate>, current: List<Candidate>): Map<String, Candidate>? {
    val matches = targets.mapValues { (_, old) ->
        current.singleOrNull { next ->
            val age = next.frame.hostTimeNs - old.frame.hostTimeNs
            old.frame.sessionId == next.frame.sessionId && old.frame.sourceId == next.frame.sourceId &&
                age in 0 until 450_000_000L && old.profileId == next.profileId &&
                old.quad.points().zip(next.quad.points()).all { (a, b) ->
                    kotlin.math.hypot(a.x - b.x, a.y - b.y) < .025
                }
        } ?: return null
    }
    return matches.takeIf { it.isNotEmpty() && it.values.distinct().size == it.size }
}

private fun Quad.points() = listOf(tl, tr, br, bl)

internal fun Candidate.positionLabel() = quad.points().let { points ->
    "(${(points.sumOf { it.x } * 25).toInt()}%, ${(points.sumOf { it.y } * 25).toInt()}%)"
}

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
)

// The operator confirms positions on a live scan. Never reuse a candidate object
// from an earlier process() call or infer identity from detection order.
internal fun resolve(targets: Map<String, Candidate>, current: List<Candidate>): Map<String, Candidate>? {
    val matches = targets.mapValues { (_, old) ->
        current.singleOrNull { next ->
            val age = next.frame.hostTimeNs - old.frame.hostTimeNs
            old.frame.sessionId == next.frame.sessionId && old.frame.sourceId == next.frame.sourceId &&
                next.frame.sequence >= old.frame.sequence && age in 0 until USB_TTL_MS * 1_000_000L && old.profileId == next.profileId &&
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

// A missing LCD can still have a tracked housing. Losing that housing, a
// discontinuity, or overlapping positions revokes the affected assignment.
internal class IdentityGuard {
    private val last = mutableMapOf<String, Long>()
    private val revoked = mutableSetOf<String>()

    fun confirm(ids: Set<String>, now: Long) {
        revoked.clear()
        last.clear()
        ids.forEach { last[it] = now }
    }

    fun observe(now: Long, positions: Map<String, Quad?>, uncertain: Set<String>): Set<String> {
        revoked.addAll(uncertain)
        for ((id, previous) in last.toMap()) {
            val quad = positions[id]
            if (quad == null || !freshUsbFrame(now, previous)) revoked.add(id)
            else last[id] = now
        }
        val a = positions["A"]?.points()
        val b = positions["B"]?.points()
        if (a != null && b != null &&
            a.minOf { it.x } < b.maxOf { it.x } && b.minOf { it.x } < a.maxOf { it.x } &&
            a.minOf { it.y } < b.maxOf { it.y } && b.minOf { it.y } < a.maxOf { it.y }) {
            revoked.addAll(last.keys)
        }
        return revoked.toSet()
    }
}

package synoptik.engine

import org.opencv.core.Mat
import synoptik.contract.*
import java.io.Closeable

/** Evidence from this frame only. Presentation and expiry remain governed by #210. */
enum class PanelIssue { IDENTITY_AMBIGUOUS, HOUSING_LOST, LCD_BOUNDARY, LCD_CONTRAST, LOW_SAMPLING }

data class PanelDiagnostics(val issue: PanelIssue?, val quad: Quad?, val samplingMinPx: Double?)

/** Borrow the returned Mat only until close, confirm or the next process call. Recheck on every repaint. */
class Panel internal constructor(
    val observation: PanelObservation,
    val diagnostics: PanelDiagnostics,
    private val crop: Mat?
) {
    fun pixelsAt(active: ActiveSession?, nowNs: Long): Mat? =
        if (presentation(observation, active, nowNs).showPixels && crop?.empty() == false) crop else null

    internal fun release() = crop?.release()
}

class Result internal constructor(
    val candidates: List<Candidate>,
    val panels: Map<String, Panel>,
    val scanned: Boolean,
    val needsConfirmation: Set<String>
) : Closeable {
    private var released = false
    override fun close() {
        if (released) return
        released = true
        panels.values.forEach { it.release() }
    }
}

private data class Track(var last: Hit, var missing: Boolean = false, var locked: Boolean = false)

/**
 * One instance per active capture session. Call serially. Reference and mask
 * are borrowed during construction only. Inputs remain owned by the caller.
 */
class OpticalEngine(
    val session: ActiveSession,
    reference: Mat,
    lcd: Quad,
    method: Features = Features.AKAZE,
    housingMask: Mat? = null
) : Closeable {
    private val detector = Detector(reference, lcd, method, housingMask)
    private var previous = Mat()
    private var last: FrameMeta? = null
    private var lastScanNs = -1L
    private var choices = emptyMap<Candidate, Hit>()
    private val tracks = linkedMapOf<String, Track>()
    private var multiple = false
    private var closed = false
    private var latest: Result? = null

    /** Replace the complete assignment atomically from a single current scan. */
    fun confirm(selection: Map<String, Candidate>) {
        check(!closed)
        require(selection.keys.none { it.isBlank() } && selection.values.distinct().size == selection.size)
        val selected = selection.mapValues { (_, candidate) ->
            Track(requireNotNull(choices[candidate]) { "Scan again before selection" })
        }
        latest?.close()
        tracks.clear()
        tracks.putAll(selected)
    }

    private fun compatible(last: Hit, hit: Hit): Boolean {
        val scale = last.q.sides().min()
        return hit.q.sides().min() / scale in .65..1.55 &&
            last.q.indices.all { last.q[it].distance(hit.q[it]) < .8 * scale }
    }

    // No ordering by x or score can confer identity. Lock ambiguous assignments
    // until explicit user confirmation, including after both housings disappear.
    private fun associate(hits: List<Hit>): Map<String, Hit> {
        val possible = tracks.mapValues { (_, track) -> hits.filter { compatible(track.last, it) } }
        val assignments = mutableMapOf<String, Hit>()
        for ((id, options) in possible) {
            val track = tracks.getValue(id)
            val chosen = options.singleOrNull()
            if (options.size > 1 || (chosen != null && possible.values.count { chosen in it } > 1)) {
                track.locked = true
            }
            if (chosen != null && !track.locked) assignments[id] = chosen
        }
        val missing = tracks.keys - assignments.keys
        if (missing.size >= 2 || (multiple && tracks.size == 1 && missing.isNotEmpty())) {
            missing.forEach { tracks.getValue(it).locked = true }
        }
        return assignments
    }

    private fun panel(id: String, meta: FrameMeta, hit: Hit?, original: Mat, luma: Mat): Panel {
        val track = tracks.getValue(id)
        track.missing = hit == null
        if (hit == null) {
            val issue = if (track.locked) PanelIssue.IDENTITY_AMBIGUOUS else PanelIssue.HOUSING_LOST
            return Panel(PanelObservation(id, meta, State.LOST, false, !track.locked, false),
                PanelDiagnostics(issue, null, null), null)
        }
        track.last = hit
        val quad = hit.q.normalized(meta.width, meta.height)
        val sampling = hit.q.sides().min()
        val issue = visibilityIssue(luma, hit.q)
        if (issue != null) {
            return Panel(PanelObservation(id, meta, State.LOST, false, true, false),
                PanelDiagnostics(issue, quad, sampling), null)
        }
        val out = Mat()
        try {
            warp(original, hit.q, 240, out)
            val state = if (sampling < 240) State.DEGRADED else State.TRACKING
            val warning = if (state == State.DEGRADED) PanelIssue.LOW_SAMPLING else null
            return Panel(PanelObservation(id, meta, state, true, true, true),
                PanelDiagnostics(warning, quad, sampling), out)
        } catch (e: Exception) {
            out.release()
            throw e
        }
    }

    /** Scan on demand, periodically, or immediately after loss of tracking. */
    fun process(frame: Mat, meta: FrameMeta, scan: Boolean = false): Result {
        check(!closed)
        require(ActiveSession(meta.sourceId, meta.sessionId, meta.kind) == session)
        require(frame.cols() == meta.width && frame.rows() == meta.height)
        val prev = last
        if (prev != null) {
            require(meta.sequence > prev.sequence && meta.hostTimeNs >= prev.hostTimeNs)
            require(meta.width == prev.width && meta.height == prev.height && meta.clockOrigin == prev.clockOrigin)
        }
        latest?.close()
        latest = null
        val current = Mat()
        val panels = linkedMapOf<String, Panel>()
        try {
            gray(frame, current)
            val gap = prev != null && meta.hostTimeNs - prev.hostTimeNs >= 500_000_000L
            if (gap && multiple) tracks.values.forEach { it.locked = true }
            var full = scan || prev == null || gap || tracks.isEmpty() ||
                meta.hostTimeNs - lastScanNs >= 250_000_000L
            var hits = emptyList<Hit>()
            if (!full) {
                val active = tracks.values.filterNot { it.missing || it.locked }
                hits = detector.flow(previous, current, active.map { it.last })
                full = hits.size != active.size ||
                    active.zip(hits).any { (track, hit) -> !compatible(track.last, hit) }
            }
            if (full) {
                hits = detector.scan(current)
                lastScanNs = meta.hostTimeNs
                multiple = multiple || hits.size > 1
            }
            val assigned = associate(hits)
            choices = if (!full) emptyMap() else hits.withIndex().associate { (index, hit) ->
                Candidate("${meta.sequence}/$index", "fm1", meta,
                    hit.q.normalized(meta.width, meta.height), hit.score, hit.q.sides().min()) to hit
            }
            for (id in tracks.keys) panels[id] = panel(id, meta, assigned[id], frame, current)
            previous.release()
            previous = current
            last = meta
            return Result(choices.keys.toList(), panels, full, tracks.filterValues { it.locked }.keys)
                .also { latest = it }
        } catch (e: Exception) {
            panels.values.forEach { it.release() }
            current.release()
            throw e
        }
    }

    override fun close() {
        if (closed) return
        closed = true
        latest?.close()
        latest = null
        previous.release()
        detector.close()
        tracks.clear()
        choices = emptyMap()
    }
}

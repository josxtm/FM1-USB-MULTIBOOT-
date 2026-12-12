package synoptik.engine

import org.opencv.core.Core
import org.opencv.core.Mat
import synoptik.contract.*
import java.io.Closeable

/** Evidence from this frame only. Presentation and expiry remain governed by #210. */
enum class PanelIssue { REPEATED_FRAME, IDENTITY_AMBIGUOUS, HOUSING_LOST, LCD_BOUNDARY, LCD_CONTRAST, LOW_SAMPLING }

data class PanelDiagnostics(
    val issue: PanelIssue?,
    val quad: Quad?,
    val samplingMinPx: Double?,
    val quality: OpticalQuality? = null,
    val renderQuad: Quad? = null
)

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

/**
 * One instance per active capture session. Call serially. Reference and mask
 * are borrowed during construction only. Inputs remain owned by the caller.
 */
class OpticalEngine private constructor(
    val session: ActiveSession,
    val profile: OpticalProfile,
    private val singleDevice: Boolean,
    private val detector: Detector
) : Closeable {
    constructor(
        session: ActiveSession,
        reference: Mat,
        lcd: Quad,
        method: Features = Features.AKAZE,
        housingMask: Mat? = null,
        profile: OpticalProfile = OpticalProfile.FM1,
        singleDevice: Boolean = false
    ) : this(session, profile, singleDevice, Detector(reference, lcd, method, housingMask, profile.aspect))

    fun exportReference(): ByteArray {
        check(!closed)
        return detector.export(profile)
    }

    companion object {
        /** Always start without assignments or single-device assumptions. */
        fun restore(session: ActiveSession, bytes: ByteArray): OpticalEngine {
            val ref = Reference.decode(bytes)
            return OpticalEngine(session, ref.profile, false, Detector(ref))
        }
    }

    private var lastChange: FrameMeta? = null
    private var frozen = false
    private var previous = Mat()
    private var last: FrameMeta? = null
    private val cadence = ScanCadence()
    private var choices = emptyMap<Candidate, Hit>()
    private val tracks = linkedMapOf<String, Track>()
    private var multiple = false
    private var closed = false
    private var latest: Result? = null

    /** A frozen calibration frame establishes the session's sequence floor only. */
    internal fun beginAfter(calibration: FrameMeta) {
        check(!closed && last == null)
        require(ActiveSession(calibration.sourceId, calibration.sessionId, calibration.kind) == session)
        last = calibration
    }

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

    // No ordering by x or score can confer identity. Lock ambiguous assignments
    // until explicit user confirmation, including after both housings disappear.
    private fun associate(hits: List<Hit>, scanned: Boolean, now: Long): Map<String, Hit> {
        val possible = tracks.mapValues { (_, track) -> hits.filter { track.compatible(it) } }
        val assignments = mutableMapOf<String, Hit>()
        for ((id, options) in possible) {
            val track = tracks.getValue(id)
            var chosen = options.singleOrNull()
            if (track.missing && multiple && tracks.size == 1) track.locked = true
            if (singleDevice && !multiple && scanned && !track.locked) {
                val remote = if (chosen == null) hits.singleOrNull() else null
                if (track.relocated(remote, now)) chosen = remote
            }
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

    private fun panel(id: String, meta: FrameMeta, hit: Hit?, original: Mat, analysis: Mat): Panel {
        val track = tracks.getValue(id)
        track.missing = hit == null
        if (hit == null) {
            track.stabilizer.reset()
            val issue = if (track.locked) PanelIssue.IDENTITY_AMBIGUOUS else PanelIssue.HOUSING_LOST
            return Panel(PanelObservation(id, meta, State.LOST, false, !track.locked, false),
                PanelDiagnostics(issue, null, null), null)
        }
        track.last = hit
        val raw = hit.q.originalCorners(analysis, original)
        val quad = raw.normalized(meta.width, meta.height)
        val sampling = raw.sides().min()
        val (issue, quality) = inspect(original, raw, profile)
        if (issue != null) {
            track.stabilizer.reset()
            return Panel(PanelObservation(id, meta, State.LOST, false, true, false),
                PanelDiagnostics(issue, quad, sampling, quality), null)
        }
        val out = Mat()
        try {
            val render = track.stabilizer.update(raw, meta.hostTimeNs, meta.width, meta.height, profile.aspect)
            warp(original, render, profile.width, profile.height, out)
            val undersampled = raw.sides().withIndex().any { (i, size) ->
                size < (if (i % 2 == 0) profile.width else profile.height)
            }
            val state = if (undersampled) State.DEGRADED else State.TRACKING
            val warning = if (state == State.DEGRADED) PanelIssue.LOW_SAMPLING else null
            return Panel(PanelObservation(id, meta, state, true, true, true),
                PanelDiagnostics(warning, quad, sampling, quality, render.normalized(meta.width, meta.height)), out)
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
            analysisFrame(frame, current)
            // Some transports refresh sequence and host time even on a stuck image.
            // Compare the entire analysis plane so a still LCD alone never blocks a neighbor.
            val live = session.kind == SourceKind.USB_UVC || session.kind == SourceKind.LOCAL_NETWORK
            val change = lastChange
            val repeated = live && change != null &&
                Core.norm(current, previous, Core.NORM_INF) == 0.0
            val observed = if (repeated) checkNotNull(change) else meta
            if (meta.hostTimeNs - observed.hostTimeNs >= 500_000_000L) {
                frozen = true
                last = meta
                choices = emptyMap()
                for ((id, track) in tracks) {
                    track.stabilizer.reset()
                    if (multiple) track.locked = true
                    panels[id] = Panel(PanelObservation(id, observed, State.STALE, false, false, false),
                        PanelDiagnostics(PanelIssue.REPEATED_FRAME, null, null), null)
                }
                current.release()
                return Result(emptyList(), panels, false, tracks.filterValues { it.locked }.keys)
                    .also { latest = it }
            }
            val gap = frozen || (prev != null && meta.hostTimeNs - prev.hostTimeNs >= 500_000_000L)
            if (gap && multiple) tracks.values.forEach { it.locked = true }
            var full = scan || prev == null || gap || tracks.isEmpty() ||
                cadence.due(meta.hostTimeNs)
            var hits = emptyList<Hit>()
            if (!full) {
                val active = tracks.values.filterNot { it.missing || it.locked }
                hits = detector.flow(previous, current, active.map { it.last })
                full = hits.size != active.size ||
                    active.zip(hits).any { (track, hit) -> !track.compatible(hit) }
            }
            if (full) {
                hits = detector.scan(current)
                multiple = multiple || hits.size > 1
            }
            val assigned = associate(hits, full, meta.hostTimeNs)
            val steady = !gap && tracks.isNotEmpty() && assigned.size == tracks.size &&
                assigned.all { (id, hit) -> tracks.getValue(id).compatible(hit, radius = .025) }
            choices = if (!full) emptyMap() else hits.withIndex().associate { (index, hit) ->
                val raw = hit.q.originalCorners(current, frame)
                Candidate("${meta.sequence}/$index", profile.id, meta,
                    raw.normalized(meta.width, meta.height), hit.score, raw.sides().min()) to hit
            }
            for (id in tracks.keys) panels[id] = panel(id, observed, assigned[id], frame, current)
            cadence.record(meta.hostTimeNs, full, steady && panels.values.all { it.observation.pixelsReady })
            previous.release()
            previous = current
            lastChange = observed
            frozen = false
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

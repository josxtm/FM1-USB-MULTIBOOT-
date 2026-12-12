package synoptik.contract

/** Coordinates in the oriented, unmirrored source image; x right, y down. */
data class Point(val x: Double, val y: Double) {
    init { require(x in 0.0..1.0 && y in 0.0..1.0) }
}

/** Ordered by physical screen corners TL, TR, BR, BL, not image extrema. */
data class Quad(val tl: Point, val tr: Point, val br: Point, val bl: Point) {
    init {
        val p = listOf(tl, tr, br, bl)
        require(p.indices.all { i ->
            val a = p[i]; val b = p[(i+1)%4]; val c = p[(i+2)%4]
            (b.x-a.x)*(c.y-b.y)-(b.y-a.y)*(c.x-b.x) > 1e-10
        }) { "Expected convex, clockwise, nondegenerate quad" }
    }
}

enum class SourceKind { USB_UVC, REPLAY, SYNTHETIC, LOCAL_NETWORK }
enum class State { SCANNING, TRACKING, DEGRADED, LOST, STALE, DISCONNECTED }
enum class ClockOrigin { HOST_RECEIPT, CAPTURE_MAPPED_TO_HOST }

data class FrameMeta(val sourceId: String, val sessionId: String, val sequence: Long,
    val hostTimeNs: Long, val clockOrigin: ClockOrigin, val kind: SourceKind,
    val width: Int, val height: Int) {
    init { require(sourceId.isNotBlank() && sessionId.isNotBlank() && sequence >= 0 && hostTimeNs >= 0 && width > 0 && height > 0) }
}

data class Candidate(val candidateId: String, val profileId: String, val frame: FrameMeta,
    val quad: Quad, val score: Double, val samplingMinPx: Double) {
    init { require(candidateId.isNotBlank() && profileId.isNotBlank() && score in 0.0..1.0 && samplingMinPx.isFinite() && samplingMinPx > 0) }
}

data class PanelObservation(val displayId: String, val frame: FrameMeta, val state: State,
    val lcdVisible: Boolean, val identityConfirmed: Boolean, val pixelsReady: Boolean) {
    init { require(displayId.isNotBlank()) }
}

data class ActiveSession(val sourceId: String, val sessionId: String, val kind: SourceKind)
data class Presentation(val state: State, val showPixels: Boolean, val live: Boolean)

/** Stateless fail-closed render policy; caller also rejects out-of-order sequences per session. */
fun presentation(observation: PanelObservation?, active: ActiveSession?, nowNs: Long,
    maxAgeNs: Long = 500_000_000L): Presentation {
    require(nowNs >= 0 && maxAgeNs > 0)
    fun hidden(state: State) = Presentation(state, false, false)
    if (active == null) return hidden(State.DISCONNECTED)
    val o = observation ?: return hidden(State.SCANNING)
    val f = o.frame
    if (f.sourceId != active.sourceId || f.sessionId != active.sessionId || f.kind != active.kind) return hidden(State.STALE)
    if (o.state == State.DISCONNECTED || o.state == State.LOST || o.state == State.STALE || o.state == State.SCANNING) return hidden(o.state)
    if (f.hostTimeNs > nowNs || nowNs - f.hostTimeNs >= maxAgeNs) return hidden(State.STALE)
    if (!o.lcdVisible || !o.identityConfirmed) return hidden(State.LOST)
    if (!o.pixelsReady) return hidden(State.DEGRADED)
    val live = active.kind == SourceKind.USB_UVC || active.kind == SourceKind.LOCAL_NETWORK
    return Presentation(o.state, true, live)
}

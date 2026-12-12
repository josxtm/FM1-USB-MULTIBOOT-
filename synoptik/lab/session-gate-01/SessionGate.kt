package synoptik.lab

import synoptik.contract.*

/** Reference adapter, metadata only. Call on one serialized owner thread. */
class SessionGate(private val maxAgeNs: Long = 500_000_000L) {
    init { require(maxAgeNs > 0) }
    data class TextureKey(val generation: Long, val displayId: String, val sequence: Long, val hostTimeNs: Long)
    private var generation = 0L
    private var active: ActiveSession? = null
    private val latest = mutableMapOf<String, PanelObservation>()

    /** Invalidate before closing old capture or launching a replacement. */
    fun start(session: ActiveSession): Long {
        stop()
        active = session
        return generation
    }
    fun stop() {
        generation = Math.incrementExact(generation)
        active = null
        latest.clear()
    }

    /** Reject late work, even if a session ID was accidentally reused. */
    fun submit(token: Long, observation: PanelObservation, nowNs: Long): Boolean {
        require(nowNs >= 0)
        val s = active ?: return false
        val f = observation.frame
        if (token != generation || f.sourceId != s.sourceId || f.sessionId != s.sessionId || f.kind != s.kind || f.hostTimeNs > nowNs) return false
        val old = latest[observation.displayId]?.frame
        if (old != null && (f.sequence <= old.sequence || f.hostTimeNs < old.hostTimeNs)) return false
        latest[observation.displayId] = observation
        return true
    }

    private fun key(o: PanelObservation) = TextureKey(generation, o.displayId, o.frame.sequence, o.frame.hostTimeNs)
    /** Producer must tag pixels with original metadata, never with a new key at draw time. */
    fun authorizedKey(displayId: String, nowNs: Long): TextureKey? {
        val o = latest[displayId]
        return if (o != null && presentation(o, active, nowNs, maxAgeNs).showPixels) key(o) else null
    }

    /** Evaluate again on every draw AND on a timer when callbacks stop. */
    fun render(displayId: String, texture: TextureKey?, nowNs: Long): Presentation {
        val o = latest[displayId]
        val p = presentation(o, active, nowNs, maxAgeNs)
        if (!p.showPixels) return p
        if (o == null || texture != key(o)) return Presentation(State.DEGRADED, false, false)
        // A qualified low-quality state must not appear as a green unqualified LIVE.
        return if (p.state == State.DEGRADED) p.copy(live = false) else p
    }
}

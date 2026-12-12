package synoptik.engine

import org.opencv.core.Mat
import synoptik.contract.*
import java.security.MessageDigest

private fun ActiveSession.meta(seq: Int, ms: Int) = FrameMeta(sourceId, sessionId, seq.toLong(),
    ms*1_000_000L, ClockOrigin.HOST_RECEIPT, kind, W, H)

private fun references(ref: Mat) {
    val old = ActiveSession("lab", "old", SourceKind.SYNTHETIC)
    val fresh = old.copy(sessionId = "new")
    for (method in Features.values()) {
        val saved = OpticalEngine(old, ref, calibration, method).use { engine ->
            scene(ref, Device(42)) { frame, _ ->
                val candidate = engine.process(frame, old.meta(9,900)).candidates.single()
                engine.confirm(mapOf("previous" to candidate))
            }
            engine.exportReference()
        }
        OpticalEngine.restore(fresh, saved).use { restored ->
            check(restored.profile == OpticalProfile.FM1 && restored.exportReference().contentEquals(saved))
            scene(ref, Device(65, page=4)) { frame, truth ->
                check(runCatching { restored.process(frame, old.meta(10,1000)) }.isFailure)
                val first = restored.process(frame, fresh.meta(0,0))
                check(first.panels.isEmpty())
                val pick = first.candidates.single()
                check(iou(pick.quad.pixels(W,H), truth.single()) > .8)
                restored.confirm(mapOf("A" to pick))
                val panel = restored.process(frame, fresh.meta(1,40)).panels.getValue("A")
                check(panel.pixelsAt(fresh, 40_000_000L) != null)
            }
        }
        println("PASS $method reference bytes=${saved.size}, fresh session and reassignment")
        if (method == Features.AKAZE) {
            fun reject(payload: ByteArray) {
                val failure = runCatching { OpticalEngine.restore(fresh, payload).close() }.exceptionOrNull()
                check(failure is IllegalArgumentException) { "Expected rejection, got $failure" }
            }
            reject(saved.copyOf(17))
            reject(saved.copyOf(saved.size - 1))
            reject(saved.clone().also { it[27] = (it[27].toInt() xor 1).toByte() })
            val body = saved.copyOf(saved.size - 32)
            body[3] = 2
            reject(body + MessageDigest.getInstance("SHA-256").digest(body))
            reject(ByteArray(8*1024*1024 + 1))
        }
    }
}

private fun freeze(ref: Mat, kind: SourceKind) {
    val session = ActiveSession("simulated", "freeze", kind)
    val isLive = kind == SourceKind.USB_UVC || kind == SourceKind.LOCAL_NETWORK
    OpticalEngine(session, ref, calibration).use { engine ->
        scene(ref, Device(38), Device(500, blue=true)) { frame, _ ->
            val initial = engine.process(frame, session.meta(0,0)).candidates.sortedBy { it.quad.tl.x }
            check(initial.size == 2)
            engine.confirm(mapOf("A" to initial.first(), "B" to initial.last()))
            val before = engine.process(frame, session.meta(1,499)).panels.getValue("A")
            check(before.pixelsAt(session, 499_000_000L) != null)
            if (isLive) check(before.pixelsAt(session, 500_000_000L) == null)
            for ((seq,ms) in listOf(500,700).withIndex()) {
                val tick = session.meta(seq+2,ms)
                val result = engine.process(frame, tick, scan=true)
                check(result.panels.size == 2)
                for (p in result.panels.values) {
                    check(!presentation(p.observation,session,tick.hostTimeNs).live)
                    if (isLive) {
                        check(p.observation.state == State.STALE && p.diagnostics.issue == PanelIssue.REPEATED_FRAME)
                        check(p.pixelsAt(session,tick.hostTimeNs) == null)
                        check(result.candidates.isEmpty() && !result.scanned)
                    } else check(p.pixelsAt(session,tick.hostTimeNs) != null)
                }
            }
        }
        scene(ref, Device(38), Device(500, blue=true, page=7)) { frame, _ ->
            val result = engine.process(frame, session.meta(4,740))
            if (isLive) {
                check(result.scanned && result.needsConfirmation == setOf("A","B"))
                check(result.panels.values.none { it.observation.pixelsReady })
                val picks = result.candidates.sortedBy { it.quad.tl.x }
                engine.confirm(mapOf("A" to picks.first(), "B" to picks.last()))
                val recovered = engine.process(frame,session.meta(5,780))
                check(recovered.panels.size == 2 && recovered.panels.values.all { it.observation.pixelsReady })
            }
        }
    }
    println("PASS simulated $kind repetitions, expiry and recovery")
}

internal fun continuityTests(ref: Mat) {
    references(ref)
    for (kind in SourceKind.values()) freeze(ref, kind)
}

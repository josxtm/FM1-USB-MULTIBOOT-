package synoptik.lab

import synoptik.contract.*

fun main() {
    val g = SessionGate()
    val usb = ActiveSession("cam", "session", SourceKind.USB_UVC)
    val t = 1_000_000_000L
    fun obs(id: String, seq: Long, time: Long = t, state: State = State.TRACKING,
            session: ActiveSession = usb) = PanelObservation(id,
        FrameMeta(session.sourceId, session.sessionId, seq, time, ClockOrigin.HOST_RECEIPT, session.kind, 1920, 1080),
        state, true, true, true)
    var checks = 0
    fun test(name: String, ok: Boolean) { check(ok) { name }; checks++; println("PASS $name") }
    val token = g.start(usb)
    test("empty session hides pixels", !g.render("A", null, t).showPixels)
    test("first frame accepted", g.submit(token, obs("A", 9), t))
    val a = g.authorizedKey("A", t)!!
    test("matching texture live", g.render("A", a, t).live)
    test("duplicate sequence rejected", !g.submit(token, obs("A", 9), t))
    test("older sequence rejected", !g.submit(token, obs("A", 8), t))
    test("future timestamp rejected", !g.submit(token, obs("A", 10, t+1), t))
    test("backward timestamp rejected", !g.submit(token, obs("A", 10, t-1), t))
    test("second panel independent", g.submit(token, obs("B", 9), t))
    val b = g.authorizedKey("B", t)!!
    test("wrong panel texture hidden", !g.render("B", a, t).showPixels)
    test("new observation accepted", g.submit(token, obs("A", 10, t+1), t+1))
    test("old texture cannot render", !g.render("A", a, t+1).showPixels)
    val a2 = g.authorizedKey("A", t+1)!!
    test("fresh texture restored", g.render("A", a2, t+1).live)
    test("loss observation accepted", g.submit(token, obs("A", 11, t+2, State.LOST), t+2))
    test("loss isolated", !g.render("A", a2, t+2).showPixels && g.render("B", b, t+2).live)
    test("499 ms still current", g.render("B", b, t+499_000_000).live)
    test("500 ms expires without callback", g.render("B", b, t+500_000_000).state == State.STALE && !g.render("B", b, t+500_000_000).showPixels)
    g.stop()
    test("stop hides all", g.render("B", b, t+2).state == State.DISCONNECTED)
    val next = g.start(usb)
    test("old generation rejected even same session ID", !g.submit(token, obs("A", 12), t+2))
    test("wrong source rejected", !g.submit(next, obs("A", 1, session=usb.copy(sourceId="other")), t+2))
    test("new generation allows sequence reset", g.submit(next, obs("A", 1, t+2, State.DEGRADED), t+2))
    val low = g.render("A", g.authorizedKey("A", t+2), t+2)
    test("degraded visible but not unqualified live", low.showPixels && !low.live && low.state == State.DEGRADED)
    val replay = usb.copy(kind=SourceKind.REPLAY)
    val rep = g.start(replay)
    test("replay accepted", g.submit(rep, obs("A", 1, session=replay), t))
    val view = g.render("A", g.authorizedKey("A", t), t)
    test("replay never live", view.showPixels && !view.live)
    println("$checks checks passed")
}

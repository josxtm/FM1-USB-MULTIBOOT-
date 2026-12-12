package synoptik.contract

fun main() {
    var count = 0
    fun test(name: String, condition: Boolean) { check(condition) { name }; count++; println("PASS $name") }
    val q = Quad(Point(.1,.1),Point(.8,.2),Point(.7,.8),Point(.2,.7))
    test("valid quad", q.tl.x == .1)
    test("crossed quad rejected", runCatching { Quad(q.tl,q.br,q.tr,q.bl) }.isFailure)
    test("degenerate quad rejected", runCatching { Quad(q.tl,q.tl,q.br,q.bl) }.isFailure)
    test("NaN coordinate rejected", runCatching { Point(Double.NaN,0.0) }.isFailure)
    val f = FrameMeta("cam", "session1", 1, 1_000_000_000, ClockOrigin.HOST_RECEIPT, SourceKind.USB_UVC, 3840,2160)
    val active = ActiveSession("cam","session1",SourceKind.USB_UVC)
    val a = PanelObservation("FM1-A", f, State.TRACKING,true,true,true)
    val now = 1_100_000_000L
    test("fresh visible USB live", presentation(a,active,now).live)
    test("expired at exact threshold", presentation(a,active,1_500_000_000).state == State.STALE)
    test("future timestamp rejected", !presentation(a,active,999_999_999).showPixels)
    test("occluded LCD hidden", !presentation(a.copy(lcdVisible=false),active,now).showPixels)
    test("ambiguous identity hidden", !presentation(a.copy(identityConfirmed=false),active,now).live)
    test("no pixels hidden", !presentation(a.copy(pixelsReady=false),active,now).showPixels)
    test("new session rejects old frames", !presentation(a,active.copy(sessionId="session2"),now).showPixels)
    test("disconnected hidden", presentation(a,null,now).state == State.DISCONNECTED)
    val replay = a.copy(frame=f.copy(kind=SourceKind.REPLAY))
    val p = presentation(replay,active.copy(kind=SourceKind.REPLAY),now)
    test("replay visible but never LIVE", p.showPixels && !p.live)
    test("no observation scanning", presentation(null,active,now).state == State.SCANNING)
    val b = a.copy(displayId="FM1-B")
    test("loss of A does not hide B", !presentation(a.copy(state=State.LOST),active,now).showPixels && presentation(b,active,now).live)
    println("$count tests passed")
}

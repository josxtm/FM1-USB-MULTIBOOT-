// SPDX-License-Identifier: GPL-3.0-only
import com.josxtm.fm1screen.protocol.*
import com.josxtm.fm1screen.transport.*

fun main() {
    S01.run()
    var ms=0L
    var tx=0
    var txBytes=0
    var snap: IntArray?=null
    var stats=MirrorStats()
    var panel: PanelState?=null
    val clock=object: SessionClock {
        override fun elapsedMillis()=ms
        override fun nanoTime()=ms*1_000_000L
    }
    fun session()=MirrorSession(clock,{ tx++;txBytes+=it.size; error("TX attempted in passive S01") },object: MirrorListener {
        override fun frameBuffer(source: FrameBuffer?,timing: FrameTiming?) { snap=source?.snapshot() }
        override fun stats(value: MirrorStats) { stats=value }
        override fun panel(state: PanelState?) { panel=state }
        override fun log(line: String) {}
        override fun controlSuspended(reason: String) {}
    })
    val s=session()
    fun feed(b: ByteArray)=s.receive(b,clock.nanoTime())
    fun tick() { ms+=2000;s.tick() }
    s.configure(Wire.AUTO,maySend=false,watch=true,remote=false)
    s.panelTelemetry=true
    feed(S01.hello())
    feed(S01.panel5)
    check(panel?.heldKeys==1)
    feed(S01.fill(255,w=240,h=240))
    feed(S01.fill(0,x=1,color=0x07e0))
    feed(S01.fill(0,x=2,color=0x001f))
    tick()
    check(stats.coverage==57600 && stats.gaps==0 && stats.blocks==2L)
    check(snap?.get(1)==FrameBuffer.argb(0x07e0) && snap?.get(2)==FrameBuffer.argb(0xf81f))
    println("PASS SCREEN: rollover, duplicate, framebuffer")
    val before=stats
    listOf(S01.midi,S01.sig,S01.stateA,S01.stateB).forEach(::feed)
    tick()
    check(stats.blocks==before.blocks && stats.gaps==before.gaps && stats.coverage==before.coverage)
    feed(S01.fill(2,x=3))
    tick()
    check(stats.coverage==57600 && stats.gaps==1 && stats.coverage==before.coverage)
    println("PASS SCREEN observation: events inert; stale coverage survives gap")
    val fragmented=S01.fill(3,x=4,color=0xffff)
    feed(fragmented.copyOfRange(0,5))
    feed(byteArrayOf(0xf8.toByte()))
    feed(fragmented.copyOfRange(5,fragmented.size))
    tick()
    check(snap?.get(4)==FrameBuffer.argb(0xffff) && stats.clockMessages==1L)
    s.inputLost(17)
    s.requestRefresh();s.key(1,true);s.button(0,true);s.master(100);s.turn(0,1);s.clearControls()
    tick()
    check(stats.lostBytes==17L && stats.coverage==57600)
    s.close()
    check(stats.coverage==0 && snap==null)
    println("PASS SCREEN: fragments/clock, lost bytes, close reset")
    val second=session()
    second.configure(Wire.AUTO,maySend=false,watch=false,remote=false)
    second.receive(S01.big2Info,clock.nanoTime())
    second.receive(S01.big2,clock.nanoTime())
    second.receive(S01.big2Sync,clock.nanoTime())
    ms+=2000;second.tick()
    check(stats.wire==Wire.BIG2 && stats.coverage==2 && stats.syncsPerSecond==1 && stats.fullFrames==0L && stats.state==StreamState.PASSIVE)
    second.close()
    check(tx==0 && txBytes==0 && stats.txMessages==0L)
    println("PASS SCREEN: passive reconnection to Big2, partial SYNC, sink calls=0 bytes=0")
}

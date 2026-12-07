// SPDX-License-Identifier: GPL-3.0-only
import com.josxtm.fm1analizer.*
import com.josxtm.fm1screen.protocol.*

fun main() {
    S01.run()
    var tx = 0
    var clock = 0L
    val an = Analyzer { if (it.direction==Direction.TX) tx++ }
    fun feed(b: ByteArray) = an.feed(Record(Direction.RX,++clock,b))
    feed(S01.hello())
    feed(S01.fill(255,w=240,h=240))
    feed(S01.fill(0,x=1,color=0x07e0))
    feed(S01.fill(0,x=2,color=0x001f))
    check(an.lcd.coverage==57600 && an.lcd.sequenceMissing==0L && an.lcd.patches==2L)
    check(an.pixels()[1]==FrameBuffer.argb(0x07e0) && an.pixels()[2]==FrameBuffer.argb(0xf81f))
    println("PASS ANALIZER: rollover, duplicate, framebuffer")
    val before=an.lcd
    listOf(S01.midi,S01.sig,S01.stateA,S01.stateB).forEach(::feed)
    check(an.lcd==before)
    feed(S01.fill(2,x=3))
    check(an.lcd.coverage==1 && an.lcd.sequenceMissing==1L)
    println("PASS ANALIZER: events inert; gap invalidates coverage")
    val fragmented=S01.fill(3,x=4)
    feed(fragmented.copyOfRange(0,5))
    feed(byteArrayOf(0xf8.toByte()))
    feed(fragmented.copyOfRange(5,fragmented.size))
    check(an.lcd.coverage==2 && an.lcd.lastFragments==2)
    an.feed(Record(Direction.GAP,++clock,byteArrayOf()))
    check(an.lcd.coverage==0 && an.telemetry==null && an.sourceGaps==1L)
    feed(S01.fill(10,w=240,h=240))
    check(an.lcd.coverage==57600 && an.lcd.sequenceMissing==1L)
    check(tx==0 && an.counts[MidiType.SYSEX]==11L)
    println("PASS ANALIZER: fragmentation/clock, RX GAP, passive rebuild, TX events=0")
}

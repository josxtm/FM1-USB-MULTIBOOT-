// SPDX-License-Identifier: GPL-3.0-only
// S01: vectores sintéticos de RX. No abre puertos ni construye solicitudes.
import com.josxtm.fm1screen.protocol.*

object S01 {
    private fun bytes(vararg v: Int) = ByteArray(v.size) { v[it].toByte() }
    fun base(cmd: Int, vararg body: Int, length: Int = body.size, checksumDelta: Int = 0): ByteArray {
        val raw = intArrayOf(0, 0x59, cmd, length and 255, (length shr 8) and 255, length shr 16) +
            body + ((body.sum().inv() + checksumDelta) and 255)
        val out = mutableListOf(0xf0)
        var acc = 0
        var n = 0
        for (x in raw) {
            acc = acc or (x shl n)
            n += 8
            while (n >= 7) { out += acc and 127; acc = acc ushr 7; n -= 7 }
        }
        if (n != 0) out += acc
        out += 0xf7
        return bytes(*out.toIntArray())
    }
    fun hello(v: Int = 5, on: Int = 1) = base(0x50, v, on, 239, 239)
    fun fill(seq: Int, x: Int = 0, y: Int = 0, w: Int = 1, h: Int = 1, color: Int = 0xf81f) =
        base(0x52, x,y,w,h,seq,color shr 8,color and 255)
    val midi = base(0x55, 9,0x90,60,100)
    val sig = base(0x56, 1,2,3,4)
    val stateA = base(0x57, 0,0,4,0,0x80,0xff)
    val stateB = base(0x57, 2,0,4,0,0x19,0x32)
    val big1 = bytes(0xf0,0x7d,0x46,0x53,1,111,1,110,1,2,31,112,3,0xf7)
    val big2Info = bytes(0xf0,0x7d,0x42,0x53,1,2,112,1,112,1,0,0xf7)
    val big2 = bytes(0xf0,0x7d,0x42,0x53,2,110,1,111,1,2,0,1,0,115,112,31,64,0xf7)
    val big2Sync = bytes(0xf0,0x7d,0x42,0x53,3,0xf7)
    val panel5 = base(0x53, *IntArray(27).also { it[2]=1 }, 1,0,100,30)
    private fun decode(w: Wire, b: ByteArray) = MirrorPackets.decode(w,b)
    private fun patch(w: Wire, b: ByteArray) = (decode(w,b) as MirrorEvent.Pixels).patch
    fun run() {
        val cases = listOf<Pair<String, () -> Boolean>>(
            "base HELLO 1/2/3/4/5/6/255" to { listOf(1,2,3,4,5,6,255).all { decode(Wire.BASE,hello(it)) == MirrorEvent.Hello(it,true) } },
            "base HELLO off" to { decode(Wire.BASE,hello(on=0)) == MirrorEvent.Hello(5,false) },
            "base HELLO invalid version geometry flags" to { listOf(hello(0),base(0x50,5,1,238,239),hello(on=2)).all { decode(Wire.BASE,it)==MirrorEvent.Invalid } },
            "base checksum and len24" to { listOf(base(0x50,5,1,239,239,checksumDelta=1),base(0x50,5,1,239,239,length=0x10004)).all { decode(Wire.BASE,it)==MirrorEvent.Invalid } },
            "base non-canonical pack7 padding" to { val p=hello(); p[p.lastIndex-1]=(p[p.lastIndex-1].toInt() or 0x40).toByte(); decode(Wire.BASE,p)==MirrorEvent.Invalid },
            "base rectangle literal and exact RGB565" to { patch(Wire.BASE,base(0x51,3,7,2,1,255,0xc1,0x80,0x1f)).let { it.x==3 && it.y==7 && it.rgb565.contentEquals(shortArrayOf(0x801f.toShort(),0x801f.toShort())) } },
            "base fill 240x240 and RGB565" to { patch(Wire.BASE,fill(0,w=240,h=240)).rgb565.let { it.size==57600 && it.all { c -> c==0xf81f.toShort() } } },
            "base reject outside x/y and width zero" to { listOf(fill(0,x=239,w=2),fill(0,y=239,h=2),fill(0,w=0)).all { decode(Wire.BASE,it)==MirrorEvent.Invalid } },
            "base RLE underflow, overflow, truncated" to { listOf(0,2,0xc1).all { decode(Wire.BASE,base(0x51,0,0,2,1,0,it))==MirrorEvent.Invalid } },
            "panel lengths 21/27 and v5 prefix only" to { listOf(base(0x53,*IntArray(21)),base(0x53,*IntArray(27)),panel5).all { decode(Wire.BASE,it) is MirrorEvent.Panel } && decode(Wire.BASE,panel5)==decode(Wire.BASE,base(0x53,*IntArray(27).also { it[2]=1 })) },
            "panel 26 B rejected vs opaque tail accepted" to { decode(Wire.BASE,base(0x53,*IntArray(26)))==MirrorEvent.Invalid && decode(Wire.BASE,base(0x53,*IntArray(29))) is MirrorEvent.Panel },
            "v5 55 56 57 classified as unknown" to { listOf(midi,sig,stateA,stateB).all { MirrorPackets.identify(it)==null && decode(Wire.BASE,it)==null } },
            "Big1 edge and RGB565" to { patch(Wire.BIG1,big1).let { it.x==238 && it.y==239 && it.width==2 && it.rgb565.all { c -> c==0xf81f.toShort() } } },
            "Big2 INFO RECT SYNC" to { decode(Wire.BIG2,big2Info)==MirrorEvent.Hello(2,true) && decode(Wire.BIG2,big2Sync)==MirrorEvent.Sync && patch(Wire.BIG2,big2).let { it.x==238 && it.y==239 && it.width==2 && it.rgb565.all { c -> c==0xf81f.toShort() } } },
            "Big2 reject unsupported INFO and trailing SYNC" to { decode(Wire.BIG2,big2Info.copyOf().also { it[5]=3 })==MirrorEvent.Invalid && decode(Wire.BIG2,big2Info.copyOf().also { it[6]=111 })==MirrorEvent.Invalid && decode(Wire.BIG2,bytes(0xf0,0x7d,0x42,0x53,3,0,0xf7))==MirrorEvent.Invalid }
        )
        for ((label,test) in cases) { check(test()) { label }; println("PASS decode: "+label) }
    }
}

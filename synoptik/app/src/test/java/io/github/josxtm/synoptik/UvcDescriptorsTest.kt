package io.github.josxtm.synoptik

import org.junit.Assert.*
import org.junit.Test

class UvcDescriptorsTest {
    private val streaming = byteArrayOf(9, 4, 1, 0, 0, 14, 2, 0, 0)
    private val audio = byteArrayOf(9, 4, 0, 0, 0, 1, 2, 0, 0)
    private val mjpeg = byteArrayOf(11, 0x24, 6, 1, 1, 0, 1, 0, 0, 0, 0)

    @Test fun parsesAdvertised4kModesWithoutNegotiatingThem() {
        val result = parseUvcModes(streaming + mjpeg + frame(7, 3840, 2160, 2, 333333, 666666)).single()
        assertEquals(UvcMode("MJPEG", 3840, 2160, listOf(333333L, 666666L), false), result)
    }

    @Test fun filtersOtherInterfacesAndTruncatedDescriptors() {
        val descriptor = frame(7, 1920, 1080, 1, 333333)
        assertTrue(parseUvcModes(audio + mjpeg + descriptor).isEmpty())
        assertTrue(parseUvcModes(streaming + mjpeg + descriptor.dropLast(1).toByteArray()).isEmpty())
        assertTrue(parseUvcModes(streaming + mjpeg + frame(7, 1920, 1080, 2, 333333)).isEmpty())
        assertTrue(parseUvcModes(streaming + mjpeg + frame(7, 1920, 1080, 1, 0)).isEmpty())
    }

    @Test fun parsesYuy2WithContinuousFrameIntervals() {
        val format = ByteArray(27).apply {
            this[0] = 27
            this[1] = 0x24
            this[2] = 4
            "YUY2".encodeToByteArray().copyInto(this, 5)
        }
        val mode = parseUvcModes(streaming + format + frame(5, 640, 480, 0, 333333, 1000000, 0)).single()
        assertEquals(UvcMode("YUY2", 640, 480, listOf(333333L, 1000000L, 0L), true), mode)
    }

    private fun frame(subtype: Int, w: Int, h: Int, intervalType: Int, vararg intervals: Int) =
        ByteArray(26 + intervals.size * 4).apply {
            this[0] = size.toByte()
            this[1] = 0x24
            this[2] = subtype.toByte()
            this[5] = w.toByte()
            this[6] = (w shr 8).toByte()
            this[7] = h.toByte()
            this[8] = (h shr 8).toByte()
            this[25] = intervalType.toByte()
            intervals.forEachIndexed { index, value ->
                repeat(4) { byte -> this[26 + index * 4 + byte] = (value shr (byte * 8)).toByte() }
            }
        }
}

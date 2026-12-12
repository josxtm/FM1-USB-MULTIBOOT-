// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.protocol

import org.junit.Assert.*
import org.junit.Test

class LiveRgb565Test {
    @Test fun primaryColorsAndLastPixelInBothOrders() {
        for (order in LiveRgb565.ByteOrder.values()) {
            val bytes = ByteArray(LiveRgb565.BYTE_COUNT)
            val expected = shortArrayOf(0xf800.toShort(), 0x07e0, 0x001f, 0xffff.toShort())
            val positions = intArrayOf(0, 1, 240, 57599)
            positions.forEachIndexed { i, p ->
                val v = expected[i].toInt() and 65535
                val high = (v ushr 8).toByte()
                val low = v.toByte()
                bytes[p * 2] = if (order == LiveRgb565.ByteOrder.HIGH_FIRST) high else low
                bytes[p * 2 + 1] = if (order == LiveRgb565.ByteOrder.HIGH_FIRST) low else high
            }
            val frame = LiveRgb565.decode(bytes, order)
            bytes.fill(0)
            val output = ShortArray(57600)
            frame.copyRgb565To(output)
            positions.forEachIndexed { i, p -> assertEquals(expected[i], output[p]) }
            assertEquals(0.toShort(), output[2])
            output.fill(0)
            frame.copyRgb565To(output)
            assertEquals(expected[0], output[0])
        }
    }

    @Test fun rejectsIncompleteAndOversizedFrames() {
        for (size in intArrayOf(0, 115199, 115201)) {
            try {
                LiveRgb565.decode(ByteArray(size), LiveRgb565.ByteOrder.HIGH_FIRST)
                fail("Accepted invalid frame size: $size")
            } catch (_: IllegalArgumentException) {
                // Expected.
            }
        }
    }
}

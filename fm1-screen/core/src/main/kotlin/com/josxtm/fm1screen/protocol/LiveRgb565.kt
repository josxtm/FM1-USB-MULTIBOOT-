// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.protocol

/** Offline adapter only. No transport, firmware commands or physical LCD claims. */
object LiveRgb565 {
    enum class ByteOrder { HIGH_FIRST, LOW_FIRST }
    const val BYTE_COUNT = 240 * 240 * 2

    /** Explicit byte order; never guess from image contents. Input is copied. */
    fun decode(bytes: ByteArray, order: ByteOrder): ScreenFrame {
        require(bytes.size == BYTE_COUNT) { "Expected a complete 240x240 RGB565 frame" }
        val pixels = ShortArray(240 * 240) { i ->
            val a = bytes[i * 2].toInt() and 255
            val b = bytes[i * 2 + 1].toInt() and 255
            (if (order == ByteOrder.HIGH_FIRST) (a shl 8) or b else (b shl 8) or a).toShort()
        }
        return ScreenFrame(pixels)
    }
}

package io.github.josxtm.synoptik

internal data class UvcMode(
    val format: String, val width: Int, val height: Int, val intervals100ns: List<Long>, val continuous: Boolean,
)

/** Reads the uncompressed and MJPEG VideoStreaming frame descriptors of a USB configuration. */
internal fun parseUvcModes(bytes: ByteArray): List<UvcMode> = buildList {
    fun u8(index: Int) = bytes[index].toInt() and 0xff
    fun u16(index: Int) = u8(index) or (u8(index + 1) shl 8)
    fun u32(index: Int) = u16(index).toLong() or (u16(index + 2).toLong() shl 16)

    var offset = 0
    var streaming = false
    var formatSubtype = 0
    var format = ""
    while (offset + 2 <= bytes.size) {
        val length = u8(offset)
        val type = u8(offset + 1)
        if (length < 2 || offset + length > bytes.size) break
        if (type == 4 && length >= 9) {
            streaming = u8(offset + 5) == 14 && u8(offset + 6) == 2 && u8(offset + 3) == 0
            formatSubtype = 0
        } else if (streaming && type == 0x24 && length >= 3) {
            when (val subtype = u8(offset + 2)) {
                4, 6 -> {
                    formatSubtype = subtype
                    format = when {
                        subtype == 6 -> "MJPEG"
                        length >= 21 -> {
                            val id = bytes.copyOfRange(offset + 5, offset + 9).decodeToString()
                            if (id.all { it in ' '..'~' }) id else "Sin comprimir"
                        }
                        else -> "Sin comprimir"
                    }
                }
                5, 7 -> if (subtype == formatSubtype + 1 && length >= 26) {
                    val width = u16(offset + 5)
                    val height = u16(offset + 7)
                    val intervalType = u8(offset + 25)
                    val count = if (intervalType == 0) 3 else intervalType
                    if (width > 0 && height > 0 && count <= (length - 26) / 4) {
                        val intervals = (0 until count).map { u32(offset + 26 + it * 4) }
                        if (intervals.take(if (intervalType == 0) 2 else count).all { it > 0 }) {
                            add(UvcMode(format, width, height, intervals, intervalType == 0))
                        }
                    }
                }
                // A following vendor/frame-based format must not inherit the previous format.
                10, 12, 16, 18, 19, 21, 22, 24 -> formatSubtype = 0
            }
        }
        offset += length
    }
}.distinct()

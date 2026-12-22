package io.github.josxtm.synoptik

internal data class UsbProfile(val width: Int, val height: Int, val fps: Int) {
    val bytes get() = width * height * 4
    override fun toString() = "MJPEG $width×$height · $fps fps solicitados"
}

// Only full-size RGBX buffers from a bounded set of MJPEG modes are accepted.
internal fun profiles(options: List<UsbProfile>, preferDetail: Boolean = true) = options.filter {
    it.width in 1..3840 && it.height in 1..2160 && it.fps in 1..30
}.distinct().sortedWith(compareBy<UsbProfile> {
    when {
        preferDetail && it.width == 3840 && it.height == 2160 -> -1
        preferDetail && (it.width > 1920 || it.height > 1080) -> 0
        preferDetail -> 1
        it.width == 1920 && it.height == 1080 -> 0
        it.width <= 1920 && it.height <= 1080 -> 1
        else -> 2
    }
}.thenByDescending { it.width * it.height }.thenByDescending { it.fps })

internal const val USB_TTL_MS = 450L
internal fun freshUsbFrame(now: Long, received: Long) = now - received in 0 until USB_TTL_MS

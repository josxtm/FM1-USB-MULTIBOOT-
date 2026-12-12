package io.github.josxtm.synoptik

import android.content.Context
import android.graphics.Bitmap
import android.media.MediaMetadataRetriever
import android.net.Uri
import kotlin.math.roundToInt
import kotlin.math.sqrt

internal class ReplaySource(context: Context, uri: Uri?) : AutoCloseable {
    private val decoder = MediaMetadataRetriever()
    val durationMs: Long
    private val sampleWidth: Int
    private val sampleHeight: Int

    init {
        try {
            if (uri == null) {
                context.resources.openRawResourceFd(R.raw.manual_demo).use { descriptor ->
                    decoder.setDataSource(descriptor.fileDescriptor, descriptor.startOffset, descriptor.length)
                }
            } else {
                decoder.setDataSource(context, uri)
            }
            durationMs = requireNotNull(decoder.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION)
                ?.toLongOrNull()?.takeIf { it > 0 && it <= Long.MAX_VALUE / 1000 })
            val width = requireNotNull(decoder.extractMetadata(MediaMetadataRetriever.METADATA_KEY_VIDEO_WIDTH)
                ?.toIntOrNull()?.takeIf { it > 1 })
            val height = requireNotNull(decoder.extractMetadata(MediaMetadataRetriever.METADATA_KEY_VIDEO_HEIGHT)
                ?.toIntOrNull()?.takeIf { it > 1 })
            val scale = minOf(1.0, 4096.0 / maxOf(width, height), sqrt(9_000_000.0 / (width.toDouble() * height)))
            sampleWidth = (width * scale).roundToInt().coerceAtLeast(2)
            sampleHeight = (height * scale).roundToInt().coerceAtLeast(2)
        } catch (failure: Exception) {
            decoder.release()
            throw failure
        }
    }

    fun frame(positionMs: Long): Bitmap? {
        val timeUs = positionMs.coerceIn(0, durationMs - 1) * 1000
        val bitmap = decoder.getScaledFrameAtTime(
            timeUs, MediaMetadataRetriever.OPTION_CLOSEST, sampleWidth, sampleHeight,
        ) ?: return null
        return if (bitmap.config == Bitmap.Config.HARDWARE) {
            bitmap.copy(Bitmap.Config.ARGB_8888, false).also { bitmap.recycle() }
        } else {
            bitmap
        }
    }

    override fun close() = decoder.release()
}

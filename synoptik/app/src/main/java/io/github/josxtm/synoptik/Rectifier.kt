package io.github.josxtm.synoptik

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Matrix
import android.graphics.Paint

internal fun rectify(frame: Bitmap, region: ManualRegion): Bitmap? {
    if (!region.isValid(frame.width, frame.height)) return null

    // Normalized coordinates describe pixel centers; Canvas coordinates describe pixel edges.
    val input = region.corners.flatMap {
        listOf(.5f + it.x * (frame.width - 1), .5f + it.y * (frame.height - 1))
    }.toFloatArray()
    val width = region.aspect.width
    val height = region.aspect.height
    val right = width - .5f
    val bottom = height - .5f
    val target = listOf(.5f to .5f, right to .5f, right to bottom, .5f to bottom)
    val output = region.outputCornerIndices().flatMap { listOf(target[it].first, target[it].second) }.toFloatArray()
    val homography = Matrix()
    val inverse = Matrix()
    if (!homography.setPolyToPoly(input, 0, output, 0, 4) || !homography.invert(inverse)) return null
    val projected = input.copyOf()
    homography.mapPoints(projected)
    if (projected.indices.any { !projected[it].isFinite() ||
            kotlin.math.abs(projected[it] - output[it]) > .5f }) return null

    return Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888).also { bitmap ->
        Canvas(bitmap).drawBitmap(frame, homography, Paint(Paint.FILTER_BITMAP_FLAG))
    }
}

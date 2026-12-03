package com.josxtm.visorpr.core

data class Point(val x: Float, val y: Float)

// Keep the complete node/panel visible where dimensions permit; no forced zoom.
fun clampPosition(position: Point, viewportWidth: Float, viewportHeight: Float, width: Float, height: Float): Point {
    require(position.x.isFinite() && position.y.isFinite() && viewportWidth.isFinite() &&
        viewportHeight.isFinite() && width.isFinite() && height.isFinite())
    require(viewportWidth >= 0 && viewportHeight >= 0 && width >= 0 && height >= 0)
    return Point(
        position.x.coerceIn(0f, (viewportWidth - width).coerceAtLeast(0f)),
        position.y.coerceIn(0f, (viewportHeight - height).coerceAtLeast(0f))
    )
}

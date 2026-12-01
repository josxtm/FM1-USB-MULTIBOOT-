package com.josxtm.visorpr.core

import kotlin.math.abs
import kotlin.math.min

data class NormalizedPosition(val x: Float, val y: Float) {
    init { require(x.isFinite() && y.isFinite() && x in 0f..1f && y in 0f..1f) }
}
fun normalizePosition(point: Point, viewportWidth: Float, viewportHeight: Float, nodeWidth: Float, nodeHeight: Float): NormalizedPosition {
    val p = clampPosition(point, viewportWidth, viewportHeight, nodeWidth, nodeHeight)
    val w = (viewportWidth - nodeWidth).coerceAtLeast(0f)
    val h = (viewportHeight - nodeHeight).coerceAtLeast(0f)
    return NormalizedPosition(if (w == 0f) 0f else p.x / w, if (h == 0f) 0f else p.y / h)
}
fun restorePosition(position: NormalizedPosition, viewportWidth: Float, viewportHeight: Float, nodeWidth: Float, nodeHeight: Float): Point =
    clampPosition(Point(position.x * (viewportWidth - nodeWidth).coerceAtLeast(0f),
        position.y * (viewportHeight - nodeHeight).coerceAtLeast(0f)), viewportWidth, viewportHeight, nodeWidth, nodeHeight)

data class NodeRect(val left: Float, val top: Float, val width: Float, val height: Float) {
    init { require(listOf(left, top, width, height).all { it.isFinite() }); require(width > 0 && height > 0) }
    val center get() = Point(left + width / 2, top + height / 2)
}
fun edgeAnchor(rect: NodeRect, toward: Point): Point {
    require(toward.x.isFinite() && toward.y.isFinite())
    val c = rect.center
    val dx = toward.x - c.x
    val dy = toward.y - c.y
    if (dx == 0f && dy == 0f) return Point(rect.left + rect.width, c.y)
    val sx = if (dx == 0f) Float.POSITIVE_INFINITY else rect.width / 2 / abs(dx)
    val sy = if (dy == 0f) Float.POSITIVE_INFINITY else rect.height / 2 / abs(dy)
    val t = min(sx, sy)
    return Point(c.x + dx * t, c.y + dy * t)
}

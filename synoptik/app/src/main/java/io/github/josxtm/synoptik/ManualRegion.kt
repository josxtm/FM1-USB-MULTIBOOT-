package io.github.josxtm.synoptik

import kotlin.math.hypot
import kotlin.math.roundToInt

internal data class Point(val x: Float, val y: Float) {
    fun inFrame() = x in 0f..1f && y in 0f..1f
}

internal enum class PanelAspect(val label: String, val ratio: Float) {
    Square("1:1", 1f),
    Wide("16:9", 16f / 9f),
    Strip("3:1", 3f),
    Portrait("3:4", 3f / 4f);

    val width get() = if (ratio >= 1f) 480 else (480 * ratio).roundToInt()
    val height get() = if (ratio >= 1f) (480 / ratio).roundToInt() else 480
}

internal data class ManualRegion(val id: String, val aspect: PanelAspect, val corners: List<Point>, val turns: Int = 0, val mirrorX: Boolean = false, val mirrorY: Boolean = false) {
    init { require(turns in 0..3) }
    fun rotated(delta: Int) = copy(turns = ((turns + delta) % 4 + 4) % 4)
    // Map source corners to output corners; dimensions remain the physical LCD aspect.
    fun outputCornerIndices(): List<Int> = (0..3).map { i ->
        var j = (i + turns) % 4
        if (mirrorX) j = listOf(1, 0, 3, 2)[j]
        if (mirrorY) j = listOf(3, 2, 1, 0)[j]
        j
    }

    fun withCorner(index: Int, point: Point) =
        copy(corners = corners.toMutableList().apply { set(index, point) })

    fun isValid(width: Int, height: Int): Boolean {
        if (width < 2 || height < 2 || corners.size != 4 || corners.any { !it.inFrame() }) return false
        val pixels = corners.map { Point(it.x * (width - 1), it.y * (height - 1)) }
        val edges = pixels.indices.map { index ->
            val start = pixels[index]
            val end = pixels[(index + 1) % 4]
            Point(end.x - start.x, end.y - start.y)
        }
        val twiceArea = pixels.indices.sumOf { index ->
            val a = pixels[index]
            val b = pixels[(index + 1) % 4]
            (a.x * b.y - a.y * b.x).toDouble()
        }
        return twiceArea >= 32 && edges.indices.all { index ->
            val a = edges[index]
            val b = edges[(index + 1) % 4]
            hypot(a.x, a.y) >= 4f && a.x * b.y - a.y * b.x > 0f
        }
    }
}

internal fun defaultRegions(demo: Boolean): List<ManualRegion> {
    val first = if (demo) {
        listOf(Point(.14f, .22f), Point(.33f, .17f), Point(.35f, .72f), Point(.12f, .76f))
    } else {
        listOf(Point(.10f, .25f), Point(.42f, .25f), Point(.42f, .75f), Point(.10f, .75f))
    }
    val second = if (demo) {
        listOf(Point(.55f, .38f), Point(.88f, .44f), Point(.84f, .70f), Point(.52f, .65f))
    } else {
        listOf(Point(.58f, .25f), Point(.90f, .25f), Point(.90f, .75f), Point(.58f, .75f))
    }
    return listOf(
        ManualRegion("A", PanelAspect.Square, first),
        ManualRegion("B", PanelAspect.Wide, second),
    )
}

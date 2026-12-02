package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.restorePosition
import kotlin.math.abs
import kotlin.random.Random

/** Geometry-only checks: viewport dimensions refer to the usable canvas, not display size. */
internal fun verifyScaleViewports(): Triple<Int,Int,Int> {
    val random = Random(20261202)
    val sizes = ScaleGraphFixture.sizes
    val viewports = listOf(1600 to 900, 1100 to 650, 900 to 500, 360 to 480,
        108 to 44, 107 to 1000, 1000 to 43, 0 to 0) +
        List(300) { random.nextInt(0, 2001) to random.nextInt(0, 1201) }
    var fitted = 0
    var fallback = 0
    var cases = 0
    for (size in sizes) {
        val ids = ScaleGraphFixture.create(size).nodes.map { it.id }
        for ((w,h) in viewports) {
            val capacity = if (w < 108 || h < 44) 0 else ((w + 10) / 118) * ((h + 10) / 54)
            val grid = graphGrid(ids,w.toFloat(),h.toFloat(),108f,44f,10f)
            check((grid != null) == (capacity >= size)) { "Capacity mismatch: $size @ $w x $h" }
            cases++
            if (grid == null) { fallback++; continue }
            fitted++
            check(grid.positions.keys.toList() == ids)
            check(grid == graphGrid(ids,w.toFloat(),h.toFloat(),108f,44f,10f))
            val points = grid.positions.values.map { restorePosition(it,w.toFloat(),h.toFloat(),108f,44f) }
            for ((i,p) in points.withIndex()) {
                check(p.x >= 0 && p.y >= 0 && p.x + 108f <= w + .01f && p.y + 44f <= h + .01f)
                for (j in i+1 until points.size) {
                    val q = points[j]
                    check(abs(p.x-q.x) >= 117.99f || abs(p.y-q.y) >= 53.99f) { "Overlap: $size @ $w x $h" }
                }
            }
        }
    }
    return Triple(cases,fitted,fallback)
}

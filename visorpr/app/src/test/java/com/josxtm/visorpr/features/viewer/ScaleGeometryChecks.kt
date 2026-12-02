package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.*
import kotlin.math.abs

/** Pure JVM regression, not a Canvas benchmark or frame-rate measurement. */
internal fun verifyScaleGeometry(size: Int): Pair<Int, Int> {
    val graph = ScaleGraphFixture.create(size)
    val rects = graph.nodes.mapIndexed { i, node ->
        node.id to NodeRect((i % 10)*140f, (i / 10)*80f, 108f, 44f)
    }.toMap().toMutableMap()
    val cache = EdgeGeometryCache()
    fun segments() = graph.edges.associate { e -> e.id to cache.segment(e.id, rects.getValue(e.source), rects.getValue(e.target)) }
    val before = segments()
    check(segments().all { (id, value) -> before.getValue(id) === value })
    val selected = graph.nodes[size/2].id
    val initial = rects.getValue(selected)
    val incident = graph.incident(selected).map { it.id }.toSet()
    check(incident.size == 4)
    var previous = before
    repeat(120) { frame ->
        rects[selected] = initial.copy(top = initial.top + (frame + 1)*.25f, left = initial.left + (frame + 1)*.125f)
        val next = segments()
        for (edge in graph.edges) {
            val line = next.getValue(edge.id)
            check((previous.getValue(edge.id) !== line) == (edge.id in incident))
            val source = rects.getValue(edge.source)
            val target = rects.getValue(edge.target)
            check(line.start == edgeAnchor(source, target.center))
            check(line.end == edgeAnchor(target, source.center))
            check(onBorder(line.start, source) && onBorder(line.end, target))
        }
        previous = next
    }
    rects[selected] = initial
    val restored = segments()
    check(restored == before)
    check(graph.edges.filterNot { it.id in incident }.all { restored.getValue(it.id) === before.getValue(it.id) })
    return incident.size to (graph.edges.size - incident.size)
}

private fun onBorder(p: Point, r: NodeRect): Boolean {
    val eps = .001f
    return p.x >= r.left-eps && p.x <= r.left+r.width+eps &&
        p.y >= r.top-eps && p.y <= r.top+r.height+eps &&
        (abs(p.x-r.left) <= eps || abs(p.x-r.left-r.width) <= eps ||
            abs(p.y-r.top) <= eps || abs(p.y-r.top-r.height) <= eps)
}

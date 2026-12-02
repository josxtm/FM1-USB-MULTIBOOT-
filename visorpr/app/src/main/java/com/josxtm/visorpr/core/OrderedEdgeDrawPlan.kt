package com.josxtm.visorpr.core

/** Retains original edge ordering and static geometry across a drag.
 * Does not skip Canvas draw calls or promise a frame-rate improvement.
 * Recreate when graph/resting positions change. UI-thread confined.
 */
internal class OrderedEdgeDrawPlan(edges: List<GraphEdge>, resting: Map<String,NodeRect>) {
    private val edges = edges.toList()
    private val resting = resting.toMap()
    private val cache = EdgeGeometryCache()
    private val baseline = this.edges.map { edge ->
        cache.segment(edge.id,this.resting.getValue(edge.source),this.resting.getValue(edge.target))
    }
    private val incident = buildMap<String,MutableList<Int>> {
        this@OrderedEdgeDrawPlan.edges.forEachIndexed { index, edge ->
            getOrPut(edge.source) { mutableListOf() }.add(index)
            getOrPut(edge.target) { mutableListOf() }.add(index)
        }
    }
    private var active = emptySet<String>()
    private var dynamic = IntArray(0)

    /** Emits all edges in original order; only incident edges consult changing geometry. */
    fun draw(moved: Map<String,NodeRect>, emit: (GraphEdge,EdgeSegment) -> Unit): Int {
        if (active != moved.keys) {
            require(moved.keys.all { it in resting })
            active = moved.keys.toSet()
            dynamic = active.flatMap { incident[it].orEmpty() }.distinct().sorted().toIntArray()
        }
        var cursor = 0
        for (i in edges.indices) {
            val edge = edges[i]
            val line = if (cursor < dynamic.size && dynamic[cursor] == i) {
                cursor++
                cache.segment(edge.id, moved[edge.source] ?: resting.getValue(edge.source),
                    moved[edge.target] ?: resting.getValue(edge.target))
            } else baseline[i]
            emit(edge,line)
        }
        return cursor
    }
}

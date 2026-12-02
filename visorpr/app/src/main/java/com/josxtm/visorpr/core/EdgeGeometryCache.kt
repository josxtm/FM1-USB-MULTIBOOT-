package com.josxtm.visorpr.core

data class EdgeSegment(val start: Point, val end: Point)

/**
 * Viewport-local cache. Confined to one UI drawing thread and one graph revision.
 * Endpoint changes invalidate only the corresponding segment. No evidence or
 * topology is inferred by this geometry cache.
 */
class EdgeGeometryCache {
    private data class Entry(val source: NodeRect, val target: NodeRect, val segment: EdgeSegment)
    private val entries = HashMap<String, Entry>()

    fun segment(id: String, source: NodeRect, target: NodeRect): EdgeSegment {
        val existing = entries[id]
        if (existing != null && existing.source == source && existing.target == target)
            return existing.segment
        val result = EdgeSegment(edgeAnchor(source, target.center), edgeAnchor(target, source.center))
        entries[id] = Entry(source, target, result)
        return result
    }
}

fun highlightedNodeIds(edges: List<GraphEdge>, highlighted: Set<String>): Set<String> =
    buildSet {
        for (edge in edges) if (edge.id in highlighted) {
            add(edge.source)
            add(edge.target)
        }
    }

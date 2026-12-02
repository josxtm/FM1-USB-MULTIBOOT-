package com.josxtm.visorpr.core

import org.junit.Assert.*
import org.junit.Test

class EdgeGeometryCacheTest {
    private val a = NodeRect(0f, 0f, 20f, 20f)
    private val b = NodeRect(100f, 0f, 20f, 20f)

    @Test fun unchangedGeometryReusesSegmentAndPreservesAnchors() {
        val cache = EdgeGeometryCache()
        val segment = cache.segment("e", a, b)
        assertEquals(Point(20f, 10f), segment.start)
        assertEquals(Point(100f, 10f), segment.end)
        assertSame(segment, cache.segment("e", a.copy(), b.copy()))
    }

    @Test fun movedEndpointsInvalidateOnlyIncidentSegmentsAtReferenceSizes() {
        for (size in listOf(10, 25, 50, 100)) {
            val cache = EdgeGeometryCache()
            val nodes = List(size) { NodeRect(it * 30f, 0f, 20f, 20f) }
            val first = (0 until size-1).map { cache.segment("e$it", nodes[it], nodes[it+1]) }
            val center = size / 2
            val moved = nodes.mapIndexed { i, node -> if (i == center) node.copy(top=50f) else node }
            val second = (0 until size-1).map { cache.segment("e$it", moved[it], moved[it+1]) }
            assertEquals(2, first.indices.count { first[it] !== second[it] })
            first.indices.forEach { i ->
                if (i != center-1 && i != center) assertSame(first[i], second[i])
            }
            // Repeated frames at the same positions must not rebuild any segment.
            repeat(60) {
                second.indices.forEach { i ->
                    assertSame(second[i], cache.segment("e$i", moved[i], moved[i+1]))
                }
            }
        }
    }

    @Test fun selectionUsesOnlyHighlightedEdges() {
        val evidence = Evidence("fixture", "2026-12-01T00:00:00Z")
        val edges = listOf(GraphEdge("a", "1", "2", "link", evidence),
            GraphEdge("b", "2", "3", "link", evidence))
        assertEquals(setOf("1", "2"), highlightedNodeIds(edges, setOf("a")))
        assertTrue(highlightedNodeIds(edges, setOf("unknown")).isEmpty())
    }

    @Test fun identicalCentersAreSafeAndReverseDirectionKeepsSeparateIds() {
        val cache=EdgeGeometryCache()
        assertEquals(Point(20f,10f),cache.segment("same",a,a).start)
        assertEquals(Point(100f,10f),cache.segment("reverse",b,a).start)
        assertEquals(Point(20f,10f),cache.segment("reverse",b,a).end)
    }
}

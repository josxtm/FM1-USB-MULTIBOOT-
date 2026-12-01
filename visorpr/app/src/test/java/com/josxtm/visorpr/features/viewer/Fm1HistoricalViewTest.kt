package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.*
import org.junit.Assert.*
import org.junit.Test

class Fm1HistoricalViewTest {
    @Test fun tabletGridFitsAllNodes() {
        val grid=graphGrid((1..16).map { it.toString() },800f,400f,108f,44f,10f)
        assertNotNull(grid)
        assertEquals(16,grid!!.positions.size)
        assertEquals(16,grid.positions.values.toSet().size)
    }
    @Test fun crampedViewportUsesList() {
        assertNull(graphGrid((1..16).map { it.toString() },200f,150f,108f,44f,10f))
    }
    @Test fun selectedPacketDoesNotHighlightUnobservedEdges() {
        val evidence=Evidence("fixture","2026-01-01T00:00:00Z")
        val at=java.time.Instant.parse("2026-01-01T00:00:00Z")
        val graph=GraphSnapshot("fixture","r",listOf(GraphNode("a","A"),GraphNode("b","B"),GraphNode("c","C")),
            listOf(GraphEdge("ab","a","b","declared",evidence),GraphEdge("bc","b","c","declared",evidence)),
            listOf(PacketEvent("e","p","ab",PacketState.RECEIVED,at,evidence)))
        assertEquals(setOf("ab"),selectedFm1Edges(graph,"packet:p"))
        assertEquals(setOf("ab","bc"),selectedFm1Edges(graph,"node:b"))
        assertTrue(selectedFm1Edges(graph,"packet:missing").isEmpty())
    }
}

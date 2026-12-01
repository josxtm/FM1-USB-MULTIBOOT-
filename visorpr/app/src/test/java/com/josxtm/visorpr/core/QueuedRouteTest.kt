package com.josxtm.visorpr.core
import java.time.Instant
import org.junit.Assert.*
import org.junit.Test
class QueuedRouteTest {
    @Test fun queuedOnlyIsNotObservedRoute() {
        val evidence=Evidence("fixture","2026-01-01T00:00:00Z")
        val graph=GraphSnapshot("fixture","r",listOf(GraphNode("a","A"),GraphNode("b","B")),
            listOf(GraphEdge("ab","a","b","declared",evidence)),
            listOf(PacketEvent("e","p","ab",PacketState.QUEUED,Instant.parse("2026-01-01T00:00:00Z"),evidence)))
        assertTrue(graph.packetEdges("p").isEmpty())
        assertEquals(1,graph.packetHistory("p").size)
    }
}

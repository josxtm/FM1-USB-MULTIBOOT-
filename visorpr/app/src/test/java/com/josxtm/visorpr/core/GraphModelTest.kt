package com.josxtm.visorpr.core

import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class GraphModelTest {
    private val t = Instant.parse("2026-01-01T00:00:00Z")
    private val evidence = Evidence("fixture:graph", t.toString())
    private val nodes = listOf(GraphNode("a", "A"), GraphNode("b", "B"), GraphNode("c", "C"))
    private val edges = listOf(GraphEdge("ab", "a", "b", "order", evidence), GraphEdge("bc", "b", "c", "order", evidence))
    private fun event(id: String, edge: String = "ab", state: PacketState = PacketState.SENT) =
        PacketEvent(id, "packet", edge, state, t, evidence)
    private fun snap(rev: String, events: List<PacketEvent> = emptyList(), scope: String = "fixture") =
        GraphSnapshot(scope, rev, nodes, edges, events)
    @Test fun initialSnapshotDoesNotAnimate() { assertTrue(snap("1", listOf(event("x"))).newEventsSince(null).isEmpty()) }
    @Test fun repeatedSnapshotDoesNotAnimate() { val s = snap("1", listOf(event("x"))); assertTrue(s.newEventsSince(s).isEmpty()) }
    @Test fun newEventOnly() {
        val a = event("a")
        val b = event("b", "bc")
        assertEquals(listOf(b), snap("2", listOf(a,b)).newEventsSince(snap("1", listOf(a))))
    }
    @Test fun declaredEdgesDoNotInventRoute() { assertEquals(listOf(edges[0]), snap("1", listOf(event("x"))).packetEdges("packet")) }
    @Test fun hiddenNodeHidesEdges() { assertEquals(listOf(edges[0]), snap("1").visibleEdges(setOf("a","b"))) }
    @Test fun queuedIsNotMovement() { assertTrue(snap("2", listOf(event("q", state = PacketState.QUEUED))).newEventsSince(snap("1")).isEmpty()) }
    @Test fun scopeSwitchDoesNotReplay() { assertTrue(snap("2", listOf(event("x")), "other").newEventsSince(snap("1")).isEmpty()) }
    @Test(expected = IllegalArgumentException::class) fun unknownEdgeRejected() { snap("1", listOf(event("x", "ac"))) }
    @Test(expected = IllegalArgumentException::class) fun duplicateEventRejected() { snap("1", listOf(event("x"), event("x"))) }
    @Test(expected = IllegalArgumentException::class) fun historyLossRejected() { snap("2").newEventsSince(snap("1", listOf(event("x")))) }
    @Test(expected = IllegalArgumentException::class) fun unchangedRevisionRejectsNewEvents() { snap("1", listOf(event("x"))).newEventsSince(snap("1")) }
}

package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.adapters.fm1.*
import com.josxtm.visorpr.core.*
import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class Fm1IncrementalTest {
    private val now=Instant.parse("2026-12-01T22:00:00Z")
    private val ev=Evidence("fixture",now.toString())
    private val nodes=listOf(GraphNode("a","A"),GraphNode("b","B"),GraphNode("c","C"))
    private val edge=GraphEdge("ab","a","b","order",ev)
    private fun event(id:String,state:PacketState)=PacketEvent(id,"packet","ab",state,now,ev)
    private fun snapshot(rev:String,events:List<PacketEvent>,link:GraphEdge=edge)=
        Fm1CurrentSnapshot(Fm1ReadResult(GraphSnapshot("fm1:auto-resolved",rev,nodes,listOf(link),events),
            emptyMap(),emptySet(),"proposed"),now)
    @Test fun initialAndRepeatedObservationNeverReplay() {
        val first=snapshot("one",listOf(event("first",PacketState.RECEIVED)))
        assertTrue(newFm1Records(null,first).isEmpty())
        assertTrue(newFm1Records(first,first.copy(checkedAt=now.plusSeconds(120))).isEmpty())
    }
    @Test fun onlyNewNonQueuedEventsAreVisualized() {
        val first=event("first",PacketState.RECEIVED)
        val next=event("new",PacketState.COMPLETED)
        val queued=event("queued",PacketState.QUEUED)
        assertEquals(listOf(next),newFm1Records(snapshot("one",listOf(first)),snapshot("two",listOf(first,next,queued))))
    }
    @Test fun missingHistoricalRecordFailsClosed() {
        assertTrue(runCatching { newFm1Records(snapshot("one",listOf(event("first",PacketState.RECEIVED))),
            snapshot("two",emptyList())) }.isFailure)
    }
    @Test fun alteredHistoricalRecordFailsClosed() {
        assertTrue(runCatching { newFm1Records(snapshot("one",listOf(event("first",PacketState.RECEIVED))),
            snapshot("two",listOf(event("first",PacketState.COMPLETED)))) }.isFailure)
    }
    @Test fun observedEdgeCannotChangeEndpoints() {
        val e=event("first",PacketState.RECEIVED)
        assertTrue(runCatching { newFm1Records(snapshot("one",listOf(e)),
            snapshot("two",listOf(e),edge.copy(target="c"))) }.isFailure)
    }
    @Test fun unchangedRevisionCannotIntroduceEvent() {
        assertTrue(runCatching { newFm1Records(snapshot("one",emptyList()),
            snapshot("one",listOf(event("new",PacketState.SENT)))) }.isFailure)
    }
}

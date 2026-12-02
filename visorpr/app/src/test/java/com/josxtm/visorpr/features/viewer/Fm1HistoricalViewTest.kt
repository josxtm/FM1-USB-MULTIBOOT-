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
    @Test fun wideTabletBalancesRowsInsteadOfFillingFirstRow() {
        val ids=(1..16).map { it.toString() }
        val grid=checkNotNull(graphGrid(ids,1600f,900f,108f,44f,10f))
        val rowSizes=grid.positions.values.groupingBy { it.y }.eachCount().values
        assertTrue(grid.rows >= 3)
        assertTrue(grid.columns < 13)
        assertTrue(rowSizes.maxOrNull()!! - rowSizes.minOrNull()!! <= 1)
        assertEquals(ids,grid.positions.keys.toList())
        assertEquals(grid,graphGrid(ids,1600f,900f,108f,44f,10f))
    }
    @Test fun allDefaultNodesStayInsideAndSeparatedAcrossSizes() {
        for(size in listOf(10,25,50,100)) {
            for((w,h) in listOf(1600f to 900f,900f to 1600f)) {
                val ids=(1..size).map { it.toString() }
                val grid=checkNotNull(graphGrid(ids,w,h,108f,44f,10f))
                val points=grid.positions.values.map { restorePosition(it,w,h,108f,44f) }
                assertEquals(size,points.size)
                for((i,p) in points.withIndex()) {
                    assertTrue(p.x >= 0f && p.x+108f <= w+.01f)
                    assertTrue(p.y >= 0f && p.y+44f <= h+.01f)
                    for(q in points.drop(i+1)) {
                        assertTrue(kotlin.math.abs(p.x-q.x) >= 117.99f ||
                            kotlin.math.abs(p.y-q.y) >= 53.99f)
                    }
                }
            }
        }
    }
    @Test fun partialRowsAreCenteredAndSingleNodeIsCentered() {
        val ids=(1..17).map { it.toString() }
        val grid=checkNotNull(graphGrid(ids,1600f,900f,108f,44f,10f))
        grid.positions.values.groupBy { it.y }.values.forEach { row ->
            assertEquals(1f,row.minOf { it.x }+row.maxOf { it.x },.0001f)
        }
        assertEquals(NormalizedPosition(.5f,.5f),
            graphGrid(listOf("only"),108f,44f,108f,44f,10f)?.positions?.get("only"))
    }
    @Test fun exactCapacityAndSingleAxisRemainUsable() {
        assertEquals(4,graphGrid(listOf("a","b","c","d"),226f,98f,108f,44f,10f)?.positions?.size)
        assertNull(graphGrid(listOf("a","b","c","d","e"),226f,98f,108f,44f,10f))
        val line=checkNotNull(graphGrid(listOf("a","b","c"),344f,44f,108f,44f,10f))
        assertEquals(1,line.rows)
        assertTrue(line.positions.values.all { it.y == .5f })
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

package com.josxtm.visorpr.features.viewer

import androidx.compose.runtime.snapshots.Snapshot
import com.josxtm.visorpr.core.NormalizedPosition
import org.junit.Assert.*
import org.junit.Test

class NodeDragPositionsTest {
    @Test fun cellsAreIndependentAcrossGraphSizes() {
        for (size in listOf(10,25,50,100)) {
            val ids=(0 until size).map { "node-$it" }
            val model=NodeDragPositions(ids)
            val a=ids.first()
            val b=ids.last()
            val first=NormalizedPosition(.3f,.4f)
            val second=NormalizedPosition(.5f,.6f)
            model[a]=first
            model[b]=second
            assertEquals(first,model.finish(a))
            assertNull(model[a])
            assertEquals(second,model[b])
            model.cancel(b)
            assertTrue(ids.all { model[it]==null })
        }
    }

    @Test fun readObservationIsPerCell() {
        val model=NodeDragPositions(listOf("a","b"))
        val readsA=mutableSetOf<Any>()
        val readsB=mutableSetOf<Any>()
        Snapshot.observe(readObserver={ readsA.add(it) },writeObserver=null) { model["a"] }
        Snapshot.observe(readObserver={ readsB.add(it) },writeObserver=null) { model["b"] }
        assertTrue(readsA.isNotEmpty())
        assertTrue(readsB.isNotEmpty())
        assertTrue(readsA.intersect(readsB).isEmpty())
    }

    @Test fun cancellationAndReplacementDoNotCommitOldCoordinates() {
        val model=NodeDragPositions(listOf("a"))
        model["a"]=NormalizedPosition(.2f,.8f)
        model.cancel("a")
        assertNull(model.finish("a"))
        model["a"]=NormalizedPosition(.9f,.1f)
        val replacement=NodeDragPositions(listOf("a"))
        assertNull(replacement.finish("a"))
        assertEquals(NormalizedPosition(.9f,.1f),model.finish("a"))
    }

    @Test fun duplicateOrUnknownNodeRejected() {
        assertTrue(runCatching { NodeDragPositions(listOf("a","a")) }.isFailure)
        val model=NodeDragPositions(listOf("a"))
        assertTrue(runCatching { model["b"]=NormalizedPosition(0f,0f) }.isFailure)
    }
}

package com.josxtm.visorpr.features.viewer

import androidx.compose.runtime.snapshots.Snapshot
import com.josxtm.visorpr.core.NormalizedPosition
import org.junit.Assert.*
import org.junit.Test

class ActiveDragPositionsTest {
    @Test fun readsOnlyMembershipAndCurrentlyMovedCells() {
        val ids = List(100) { "node-$it" }
        val model = NodeDragPositions(ids)
        fun reads(block: () -> Unit): Set<Any> {
            val observed = mutableSetOf<Any>()
            Snapshot.observe(readObserver = { observed.add(it) }, writeObserver = null) { block() }
            return observed
        }
        val emptyReads = reads { assertTrue(model.movedPositions().isEmpty()) }
        val p = NormalizedPosition(.2f,.3f)
        model[ids.first()] = p
        model[ids.last()] = p
        val movedReads = reads { assertEquals(mapOf(ids.first() to p, ids.last() to p), model.movedPositions()) }
        assertEquals(1, emptyReads.size)
        assertEquals(3, movedReads.size)
        assertTrue(movedReads.intersect(reads { model[ids[50]] }).isEmpty())
        assertEquals(p, model.finish(ids.first()))
        model.cancel(ids.last())
        assertTrue(model.movedPositions().isEmpty())
    }

    @Test fun repeatedUpdatesAndCancellationDoNotLeaveStaleMembership() {
        val ids = List(100) { "node-$it" }
        val model = NodeDragPositions(ids)
        repeat(1000) { i ->
            val id = ids[i % ids.size]
            val point = NormalizedPosition(.25f,.75f)
            model[id] = point
            model[id] = NormalizedPosition(.5f,.5f)
            assertEquals(mapOf(id to NormalizedPosition(.5f,.5f)), model.movedPositions())
            if (i % 2 == 0) model.cancel(id) else assertNotNull(model.finish(id))
            assertTrue(model.movedPositions().isEmpty())
        }
        assertTrue(runCatching { model["unknown"] = NormalizedPosition(0f,0f) }.isFailure)
        assertTrue(model.movedPositions().isEmpty())
    }
}

package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.PrLifecycle
import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class OfflineSampleTest {
    @Test fun eachPullKeepsItsOwnIdentityAndEvidence() {
        for (pr in OfflineSample.pulls) {
            val graph = pr.relations()
            assertEquals(pr.sha, graph.revision)
            assertEquals(listOf(pr.headId to pr.prId, pr.prId to pr.baseId),
                graph.edges.map { it.source to it.target })
            assertTrue(graph.edges.all { it.evidence.reference == pr.url &&
                it.evidence.observedAtUtc == OfflineSample.observedAt })
            assertTrue(graph.events.isEmpty())
            assertFalse(Instant.parse(pr.updated).isAfter(Instant.parse(OfflineSample.observedAt)))
        }
    }

    @Test fun twoPullsShareTheSameTargetBranchButKeepDistinctSourceAndPullNodes() {
        val first = OfflineSample.pulls.first()
        val second = OfflineSample.pulls.last()
        assertEquals(first.baseId, second.baseId)
        assertNotEquals(first.headId, second.headId)
        assertNotEquals(first.prId, second.prId)
        assertEquals(setOf(PrLifecycle.OPEN, PrLifecycle.MERGED), OfflineSample.pulls.map { it.lifecycle }.toSet())
    }
}

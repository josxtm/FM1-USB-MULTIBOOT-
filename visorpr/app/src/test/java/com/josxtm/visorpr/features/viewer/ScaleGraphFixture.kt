package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.Evidence
import com.josxtm.visorpr.core.GraphEdge
import com.josxtm.visorpr.core.GraphNode
import com.josxtm.visorpr.core.GraphSnapshot

/** Test-only topology. Never a source of production or observed FM1 data. */
internal object ScaleGraphFixture {
    val sizes = listOf(10, 25, 50, 100)
    fun create(size: Int): GraphSnapshot {
        require(size in sizes)
        val scope = "qa-synthetic-$size"
        val evidence = Evidence("synthetic-test-only:$scope", "1970-01-01T00:00:00Z")
        val nodes = List(size) { i -> GraphNode("qa-$i", "QA $i") }
        val edges = nodes.flatMapIndexed { i, node ->
            listOf(1, 3).map { step ->
                val target = nodes[(i + step) % size]
                GraphEdge("qa-$i-$step", node.id, target.id, "synthetic-test-only", evidence)
            }
        }
        return GraphSnapshot(scope, "$scope-v1", nodes, edges, emptyList())
    }
}

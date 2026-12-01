package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.Evidence
import com.josxtm.visorpr.core.GraphEdge
import com.josxtm.visorpr.core.GraphNode
import com.josxtm.visorpr.core.GraphSnapshot
import com.josxtm.visorpr.core.PrLifecycle

data class SamplePr(
    val number: Int,
    val title: String,
    val author: String,
    val head: String,
    val base: String,
    val sha: String,
    val updated: String,
    val lifecycle: PrLifecycle,
    val repository: String = OfflineSample.repository,
    val observedAt: String = OfflineSample.observedAt,
    val live: Boolean = false
) {
    val url get() = "https://github.com/$repository/pull/$number"
    val prId get() = "pr:$number"
    val headId get() = if (live) "origin:$head" else "branch:$head"
    val baseId get() = if (live) "destination:$base" else "branch:$base"

    fun relations(): GraphSnapshot {
        val source = Evidence(url, observedAt)
        return GraphSnapshot(if (live) "authorized:$repository" else repository, sha,
            listOf(GraphNode(headId, "Origen"), GraphNode(prId, "PR #$number"), GraphNode(baseId, "Destino")),
            listOf(GraphEdge("$prId:head", headId, prId, "Rama de origen", source),
                GraphEdge("$prId:base", prId, baseId, "Rama de destino", source)),
            emptyList())
    }
}

object OfflineSample {
    const val repository = "josxtm/FM1-USB-MULTIBOOT-"
    const val observedAt = "2026-12-01T03:52:27Z"
    val pulls = listOf(
        SamplePr(
            number = 106,
            title = "docs(Radar): normalización detallada FM1 DOCUMENTATION STANDARD v1.0",
            author = "josxtm",
            head = "docs/radar-documentation-standard-v1",
            base = "docs/fm1-practice",
            sha = "f58aa7b8f9859b452716ebe0b82964227fbe1449",
            updated = "2026-12-01T03:49:17Z",
            lifecycle = PrLifecycle.OPEN
        ),
        SamplePr(
            number = 104,
            title = "docs(kb): conservación continua del conocimiento y evidencias",
            author = "josxtm",
            head = "docs/kb-continuous-maintenance",
            base = "docs/fm1-practice",
            sha = "4995bd63d825ca200bb05d26b3f723e42a1d19bd",
            updated = "2026-12-01T03:12:16Z",
            lifecycle = PrLifecycle.MERGED
        )
    )
}

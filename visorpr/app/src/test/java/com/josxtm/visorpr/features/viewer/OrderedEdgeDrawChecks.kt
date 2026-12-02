package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.*

internal fun verifyOrderedEdgePlan(): Int {
    var cases = 0
    for (size in ScaleGraphFixture.sizes) {
        val graph = ScaleGraphFixture.create(size)
        val rest = graph.nodes.mapIndexed { i,n -> n.id to NodeRect((i%10)*140f,(i/10)*80f,108f,44f) }.toMap()
        val plan = OrderedEdgeDrawPlan(graph.edges,rest)
        val baseline = graph.edges.associate { e -> e.id to EdgeSegment(edgeAnchor(rest.getValue(e.source),rest.getValue(e.target).center),edgeAnchor(rest.getValue(e.target),rest.getValue(e.source).center)) }
        val identities = mutableMapOf<String,EdgeSegment>()
        check(plan.draw(emptyMap()) { e,line -> identities[e.id] = line } == 0)
        for (step in 0 until 150) {
            val ids = when(step % 5) { 0 -> emptyList(); 1,2 -> listOf("qa-0"); 3 -> listOf("qa-0","qa-1"); else -> listOf("qa-0","qa-${size/2}") }
            val moved = ids.associateWith { id -> rest.getValue(id).let { it.copy(left=it.left+step*.125f,top=it.top+step*.25f) } }
            val order = mutableListOf<String>()
            val count = plan.draw(moved) { e,line ->
                order.add(e.id)
                val a = moved[e.source] ?: rest.getValue(e.source)
                val b = moved[e.target] ?: rest.getValue(e.target)
                check(line == EdgeSegment(edgeAnchor(a,b.center),edgeAnchor(b,a.center)))
                if (e.source !in moved && e.target !in moved) {
                    check(line == baseline.getValue(e.id))
                    check(line === identities.getValue(e.id))
                }
            }
            check(order == graph.edges.map { it.id })
            check(count == graph.edges.count { it.source in moved || it.target in moved })
            cases++
        }
        check(plan.draw(emptyMap()) { e,line -> check(line === identities.getValue(e.id)) } == 0)
        check(runCatching { plan.draw(mapOf("missing" to rest.values.first())) { _,_ -> } }.exceptionOrNull() is IllegalArgumentException)
        val changed = rest + ("qa-0" to rest.getValue("qa-0").copy(top=123f))
        val rebuilt = OrderedEdgeDrawPlan(graph.edges,changed)
        check(rebuilt.draw(emptyMap()) { e,line ->
            val a=changed.getValue(e.source); val b=changed.getValue(e.target)
            check(line == EdgeSegment(edgeAnchor(a,b.center),edgeAnchor(b,a.center)))
        } == 0)
    }
    return cases
}

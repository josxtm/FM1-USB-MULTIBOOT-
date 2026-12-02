package com.josxtm.visorpr.features.viewer

internal fun verifyScaleFixtures() {
    for (size in ScaleGraphFixture.sizes) {
        val g = ScaleGraphFixture.create(size)
        val again = ScaleGraphFixture.create(size)
        check(g.scope == "qa-synthetic-$size" && g.revision == again.revision)
        check(g.nodes == again.nodes && g.edges == again.edges)
        check(g.nodes.size == size && g.edges.size == size * 2)
        check(g.events.isEmpty() && g.newEventsSince(again).isEmpty())
        check(g.edges.map { it.source to it.target }.toSet().size == size * 2)
        check(g.edges.all { it.source != it.target && it.kind == "synthetic-test-only" && it.evidence.reference.startsWith("synthetic-test-only:") })
        check(g.nodes.all { g.incident(it.id).size == 4 })
        val visible = g.nodes.take(size / 2).map { it.id }.toSet()
        check(g.visibleEdges(visible) == g.edges.filter { it.source in visible && it.target in visible })
        check(g.packetEdges("unknown").isEmpty())
    }
    for (size in listOf(-1, 0, 9, 11, 101)) {
        check(runCatching { ScaleGraphFixture.create(size) }.exceptionOrNull() is IllegalArgumentException)
    }
}

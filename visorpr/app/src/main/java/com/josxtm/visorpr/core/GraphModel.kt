package com.josxtm.visorpr.core

import java.time.Instant

data class GraphNode(val id: String, val label: String) {
    init { require(id.isNotBlank() && label.isNotBlank()) }
}
data class GraphEdge(val id: String, val source: String, val target: String, val kind: String, val evidence: Evidence) {
    init { require(listOf(id, source, target, kind).all { it.isNotBlank() }); require(source != target) }
}
enum class PacketState { QUEUED, SENT, RECEIVED, COMPLETED, BLOCKED }
data class PacketEvent(val id: String, val packetId: String, val edgeId: String, val state: PacketState, val at: Instant, val evidence: Evidence) {
    init { require(listOf(id, packetId, edgeId).all { it.isNotBlank() }) }
}
class GraphSnapshot(
    val scope: String,
    val revision: String,
    nodes: List<GraphNode>,
    edges: List<GraphEdge>,
    events: List<PacketEvent>
) {
    val nodes = nodes.toList()
    val edges = edges.toList()
    val events = events.toList()
    private val byEdge = this.edges.associateBy { it.id }
    init {
        require(scope.isNotBlank() && revision.isNotBlank())
        val nodeIds = this.nodes.map { it.id }.toSet()
        require(nodeIds.size == this.nodes.size)
        require(byEdge.size == this.edges.size)
        require(this.edges.all { it.source in nodeIds && it.target in nodeIds })
        require(this.events.map { it.id }.toSet().size == this.events.size)
        require(this.events.all { it.edgeId in byEdge })
    }
    fun visibleEdges(visible: Set<String>) = edges.filter { it.source in visible && it.target in visible }
    fun incident(nodeId: String) = edges.filter { it.source == nodeId || it.target == nodeId }
    // Only observed edges; do not construct an inferred route through intermediate nodes.
    fun packetHistory(packetId: String) = events.filter { it.packetId == packetId }
        .sortedWith(compareBy<PacketEvent> { it.at }.thenBy { it.id })
    fun packetEdges(packetId: String) = packetHistory(packetId)
        .filter { it.state != PacketState.QUEUED }
        .map { byEdge.getValue(it.edgeId) }.distinctBy { it.id }
    // No animation on initial load, scope change, or repeated ID. A removed or
    // altered historical event must be reconciled, not silently replayed.
    fun newEventsSince(previous: GraphSnapshot?): List<PacketEvent> {
        if (previous == null || scope != previous.scope) return emptyList()
        val current = events.associateBy { it.id }
        require(previous.events.all { current[it.id] == it }) { "Historical event removed or changed" }
        val known = previous.events.map { it.id }.toSet()
        if (revision == previous.revision) {
            require(events.all { it.id in known }) { "Events changed without revision change" }
            return emptyList()
        }
        return events.filter { it.id !in known && it.state != PacketState.QUEUED }
            .sortedWith(compareBy<PacketEvent> { it.at }.thenBy { it.id })
    }
}

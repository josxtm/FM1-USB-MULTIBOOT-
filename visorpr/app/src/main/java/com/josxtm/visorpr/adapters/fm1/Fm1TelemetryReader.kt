package com.josxtm.visorpr.adapters.fm1

import com.josxtm.visorpr.core.*
import java.time.Instant
import java.util.Locale
import org.json.JSONArray
import org.json.JSONObject

data class Fm1Document(val commit: String, val path: String, val blob: String, val json: String)
data class Fm1ReadResult(val graph: GraphSnapshot, val sourceBlobs: Map<String,String>,
    val unavailableProducers: Set<String>, val declaredTopologyStatus: String,
    val mapProtocol: String? = null,
    val producerCoverage: List<Fm1ProducerCoverage> = emptyList(),
    val moduleStatuses:Map<String,Fm1ModuleStatus> = emptyMap())

data class Fm1ModuleStatus(val key:String,val publishedState:String,val updatedAt:Instant,val stage:String,
    val summary:String,val nextStep:String,val blockers:List<String>,val sourceBlob:String)

data class Fm1ProducerCoverage(val producer: String, val path: String, val blob: String?, val eventCount: Int?) {
    init { require((blob == null) == (eventCount == null)); require(eventCount == null || eventCount >= 0) }
}

object Fm1TelemetryReader {
    private const val topologyPath = "dashboard/data/god-mode-topology.json"
    private const val pilotPath = "dashboard/data/god-mode-events/analyzer.json"
    private val knownProducers = setOf("analyzer","practice","knowledge-radar","wifi")
    private val sha = Regex("[0-9a-f]{40}")
    private fun JSONArray.objects() = (0 until length()).map { getJSONObject(it) }
    private fun JSONObject.text(key: String) = getString(key).also { require(it.isNotBlank()) }
    private fun JSONObject.checkedSha(key: String) = text(key).also { require(sha.matches(it)) }
    private fun JSONObject.arrayOrEmpty(key: String) = if (has(key)) getJSONArray(key) else JSONArray()

    // All files must originate in the same revision. The caller must retrieve their
    // bytes from a trusted source, and retain the commit/blob identifiers.
    fun read(commit: String, documents: List<Fm1Document>, observedAt: Instant): Fm1ReadResult {
        require(sha.matches(commit))
        require(documents.all { it.commit == commit && sha.matches(it.blob) })
        require(documents.map { it.path }.toSet().size == documents.size)
        val byPath = documents.associateBy { it.path }
        val topology = byPath[topologyPath] ?: error("Topology missing")
        val map = JSONObject(topology.json)
        require(map.getInt("schema") == 1)
        val topologyStatus = map.text("status")
        require(topologyStatus in setOf("proposed","declared"))
        val nodes = map.getJSONArray("nodes").objects().map { GraphNode(it.text("id"),it.text("id")) }
        val edges = map.getJSONArray("edges").objects().map {
            require(it.text("status") == "declared")
            GraphEdge(it.text("id"),it.text("source"),it.text("target"),it.text("kind"),
                Evidence("$topologyPath@${topology.blob}",observedAt.toString()))
        }
        val byEdge = edges.associateBy { it.id }
        val events = mutableListOf<PacketEvent>()
        fun add(row: JSONObject, producer: String, path: String, kind: String) {
            val id = row.text("id")
            require(id.length <= 96 && id.all { it.code in 33..126 })
            val edgeId = row.text("edge_id")
            val edge = byEdge[edgeId] ?: error("Unknown event edge")
            val state = PacketState.valueOf(row.text("state").uppercase(Locale.ROOT))
            val instant = Instant.parse(row.text("timestamp"))
            require(!instant.isAfter(observedAt))
            val detail = row.text("evidence")
            val packet = when(kind) {
                "pilot","order" -> {
                    require(edge.kind == "order" && edge.source == "orders" && edge.target == producer)
                    require(state in setOf(PacketState.RECEIVED,PacketState.COMPLETED,PacketState.BLOCKED))
                    if(kind == "order") {
                        row.checkedSha("order_blob")
                        if(state == PacketState.COMPLETED) row.checkedSha("reference")
                    }
                    val order = row.text("order_id")
                    // One order may have several independent recipients, not a single traversed route.
                    "$order:$producer"
                }
                else -> {
                    row.checkedSha("reference")
                    val endpoints = if(producer == "knowledge-radar") setOf(producer,"radar","knowledge") else setOf(producer)
                    require(when(state) {
                        PacketState.SENT -> edge.source in endpoints
                        PacketState.RECEIVED,PacketState.COMPLETED,PacketState.BLOCKED -> edge.target in endpoints
                        PacketState.QUEUED -> edge.source in endpoints
                    })
                    row.text("packet_id")
                }
            }
            // Stable per-event evidence: revision/blob of the enclosing file is stored
            // separately, so a later append never mutates old event identity.
            val reference = row.optString("reference","")
            val orderBlob = row.optString("order_blob","")
            val stableEvidence = "$path#$id | $reference | $orderBlob | $detail"
            events += PacketEvent(id,packet,edgeId,state,instant,Evidence(stableEvidence,instant.toString()))
        }
        byPath[pilotPath]?.let { doc ->
            val pilot = JSONObject(doc.json)
            require(pilot.getInt("schema") == 1 && pilot.text("node") == "analyzer")
            pilot.getJSONArray("events").objects().forEach { add(it,"analyzer",pilotPath,"pilot") }
        }
        val unavailable = mutableSetOf<String>()
        val coverage = mutableListOf<Fm1ProducerCoverage>()
        coverage += Fm1ProducerCoverage("analyzer (piloto)",pilotPath,byPath[pilotPath]?.blob,
            if(byPath[pilotPath] == null) null else events.size)
        for(producer in knownProducers) {
            val path = "dashboard/data/status/$producer.json"
            val doc = byPath[path]
            if(doc == null) {
                unavailable += producer
                coverage += Fm1ProducerCoverage(producer,path,null,null)
                continue
            }
            val before = events.size
            val status = JSONObject(doc.json)
            require(status.getInt("schema") == 1 && status.text("key") == producer)
            status.arrayOrEmpty("auto_resolved_events").objects().forEach { add(it,producer,path,"order") }
            status.arrayOrEmpty("auto_resolved_packets").objects().forEach { add(it,producer,path,"packet") }
            coverage += Fm1ProducerCoverage(producer,path,doc.blob,events.size-before)
        }
        val statuses=(knownProducers+"agenda").mapNotNull { producer ->
            val doc=byPath["dashboard/data/status/$producer.json"] ?: return@mapNotNull null
            val row=JSONObject(doc.json)
            require(row.getInt("schema")==1 && row.text("key")==producer)
            val state=row.optString("status","").takeIf { it.isNotBlank() } ?: return@mapNotNull null
            val stamp=row.optString("updated_at","").takeIf { it.isNotBlank() } ?: return@mapNotNull null
            val at=Instant.parse(stamp)
            require(!at.isAfter(observedAt))
            val blocks=row.arrayOrEmpty("blockers")
            producer to Fm1ModuleStatus(producer,state,at,row.optString("stage",""),row.optString("summary",""),
                row.optString("next_step",""),(0 until blocks.length()).map { blocks.getString(it) },doc.blob)
        }.toMap()
        val protocol = map.optString("protocol","").takeIf { it.isNotBlank() }
        return Fm1ReadResult(GraphSnapshot("fm1:auto-resolved",commit,nodes,edges,events),
            documents.associate { it.path to it.blob },unavailable,topologyStatus,protocol,coverage.toList(),statuses)
    }
}

package com.josxtm.visorpr.features.viewer

import android.content.Context
import com.josxtm.visorpr.adapters.fm1.*
import com.josxtm.visorpr.core.*
import java.time.Instant
import org.json.JSONArray
import kotlin.math.ceil

object Fm1HistoricalSource {
    const val revision = "b8e850e0f6bfbc0cbde158efb446a4718413801c"
    const val observedAt = "2026-12-01T04:14:00Z"
    fun load(context: Context): Fm1ReadResult {
        val raw = context.assets.open("fm1/observed-snapshot.json").bufferedReader().use { it.readText() }
        val array = JSONArray(raw)
        val docs = (0 until array.length()).map {
            val row = array.getJSONObject(it)
            Fm1Document(revision,row.getString("path"),row.getString("sourceBlob"),row.getJSONObject("body").toString())
        }
        return Fm1TelemetryReader.read(revision,docs,Instant.parse(observedAt))
    }
}
data class GraphGrid(val columns: Int,val rows: Int,val positions: Map<String,NormalizedPosition>)
fun graphGrid(ids: List<String>, width: Float,height: Float,nodeWidth: Float,nodeHeight: Float,gap: Float): GraphGrid? {
    require(ids.distinct().size == ids.size)
    require(listOf(width,height,nodeWidth,nodeHeight,gap).all { it.isFinite() && it >= 0 })
    require(nodeWidth > 0 && nodeHeight > 0)
    if(ids.isEmpty()) return GraphGrid(0,0,emptyMap())
    if(width < nodeWidth || height < nodeHeight) return null
    val capacity = ((width+gap)/(nodeWidth+gap)).toInt().coerceAtLeast(1)
    val columns = minOf(ids.size,capacity)
    val rows = ceil(ids.size.toDouble()/columns).toInt()
    if(rows * nodeHeight + (rows-1)*gap > height) return null
    return GraphGrid(columns,rows,ids.mapIndexed { i,id ->
        val x = if(columns == 1) .5f else (i%columns).toFloat()/(columns-1)
        val y = if(rows == 1) .5f else (i/columns).toFloat()/(rows-1)
        id to NormalizedPosition(x,y)
    }.toMap())
}
fun selectedFm1Edges(graph: GraphSnapshot,selection: String?): Set<String> = when {
    selection == null -> emptySet()
    selection.startsWith("packet:") -> graph.packetEdges(selection.removePrefix("packet:")).map { it.id }.toSet()
    selection.startsWith("node:") -> graph.incident(selection.removePrefix("node:")).map { it.id }.toSet()
    else -> emptySet()
}

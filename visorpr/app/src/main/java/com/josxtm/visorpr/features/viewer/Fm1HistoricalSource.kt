package com.josxtm.visorpr.features.viewer

import android.content.Context
import com.josxtm.visorpr.adapters.fm1.*
import com.josxtm.visorpr.core.*
import java.time.Instant
import org.json.JSONArray
import kotlin.math.min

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
    if(ids.size == 1) return GraphGrid(1,1,mapOf(ids.single() to NormalizedPosition(.5f,.5f)))
    val columnCapacity = ((width+gap)/(nodeWidth+gap)).toInt().coerceIn(1,ids.size)
    val rowCapacity = ((height+gap)/(nodeHeight+gap)).toInt().coerceIn(1,ids.size)
    // Choose a feasible grid that maximizes the minimum centre-to-centre
    // distance on occupied axes. No dependency on selection or event order.
    var bestRows = 0
    var bestColumns = 0
    var bestSpacing = -1f
    for(rows in 1..rowCapacity) {
        val columns = (ids.size-1)/rows+1
        if(columns > columnCapacity) continue
        val dx = if(columns == 1) Float.POSITIVE_INFINITY else (width-nodeWidth)/(columns-1)
        val dy = if(rows == 1) Float.POSITIVE_INFINITY else (height-nodeHeight)/(rows-1)
        val spacing = min(dx,dy)
        if(spacing > bestSpacing) {
            bestRows = rows
            bestColumns = columns
            bestSpacing = spacing
        }
    }
    if(bestRows == 0) return null
    // Distribute the remainder across rows instead of leaving a short last row.
    // Keep each row centred with the same horizontal spacing.
    val positions = linkedMapOf<String,NormalizedPosition>()
    var index = 0
    for(row in 0 until bestRows) {
        val count = ids.size/bestRows + if(row < ids.size%bestRows) 1 else 0
        val y = if(bestRows == 1) .5f else row.toFloat()/(bestRows-1)
        for(column in 0 until count) {
            val x = if(bestColumns == 1) .5f
                else (column+(bestColumns-count)/2f)/(bestColumns-1)
            positions[ids[index++]] = NormalizedPosition(x,y)
        }
    }
    return GraphGrid(bestColumns,bestRows,positions)
}
fun selectedFm1Edges(graph: GraphSnapshot,selection: String?): Set<String> = when {
    selection == null -> emptySet()
    selection.startsWith("packet:") -> graph.packetEdges(selection.removePrefix("packet:")).map { it.id }.toSet()
    selection.startsWith("node:") -> graph.incident(selection.removePrefix("node:")).map { it.id }.toSet()
    else -> emptySet()
}

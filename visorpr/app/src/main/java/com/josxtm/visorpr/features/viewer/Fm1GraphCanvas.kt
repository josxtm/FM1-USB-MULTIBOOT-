package com.josxtm.visorpr.features.viewer

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.testTagsAsResourceId
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import com.josxtm.visorpr.adapters.fm1.Fm1ModuleStatus
import java.time.Instant
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.core.*
import kotlin.math.roundToInt

/** Shared production renderer; synthetic graphs are supplied only by test code.
 * The caller owns evidence, selection, and persistence. Animation values are
 * read inside the marker Canvas to keep base draw invalidation independent.
 */
@Composable
internal fun Fm1GraphCanvas(
    graph: GraphSnapshot,
    selection: String?,
    select: (String?) -> Unit,
    saved: Map<String, NormalizedPosition>,
    positionScope: String,
    orientation: String,
    onMove: (String, NormalizedPosition) -> Unit,
    modifier: Modifier = Modifier,
    marker: () -> PacketEvent? = { null },
    pulseProgress: () -> Float = { 0f },
    publishedStatuses:Map<String,Fm1ModuleStatus> = emptyMap(),
    now:Instant=Instant.EPOCH,
    showRecordedPackets:Boolean=false,
    immersive:Boolean=false
) {
    val colors = MaterialTheme.colorScheme
    val highlighted = remember(graph,selection) { selectedFm1Edges(graph,selection) }
    val highlightedNodes = remember(graph,highlighted) { highlightedNodeIds(graph.edges,highlighted) }
    val edgesById = remember(graph) { graph.edges.associateBy { it.id } }
    val recorded=remember(graph,selection,showRecordedPackets) {
        if(!showRecordedPackets) emptyMap() else latestPacketEdges(if(selection?.startsWith("packet:")==true) graph.packetHistory(selection.removePrefix("packet:")) else graph.events)
    }
    val currentMove by rememberUpdatedState(onMove)
    val shape = RoundedCornerShape(14.dp)
    val frame=if(immersive) Modifier.background(colors.surfaceVariant) else
        Modifier.clip(shape).background(colors.surfaceVariant).border(1.dp,colors.outline,shape).padding(6.dp)
    BoxWithConstraints(modifier.fillMaxWidth().then(frame)
        .semantics { testTagsAsResourceId = true }.testTag("visorpr_graph_viewport")) {
        val density=LocalDensity.current
        val width=with(density){maxWidth.toPx()}
        val height=with(density){maxHeight.toPx()}
        val nw=with(density){108.dp.toPx()}
        val nh=with(density){44.dp.toPx()}
        val gap=with(density){10.dp.toPx()}
        val grid=remember(graph,width,height,nw,nh,gap) { graphGrid(graph.nodes.map { it.id },width,height,nw,nh,gap) }
        if(grid == null) {
            LazyColumn(Modifier.fillMaxSize()) {
                item { Text("Área reducida · lista de nodos",style=MaterialTheme.typography.labelSmall) }
                items(graph.nodes,key={it.id}) { n ->
                    Text(n.label,Modifier.fillMaxWidth().clickable { select("node:${n.id}") }.padding(9.dp),
                        color=if(selection=="node:${n.id}") colors.primary else colors.onSurface)
                }
            }
        } else {
            val dragging=remember(positionScope,graph,orientation,width,height){
                NodeDragPositions(graph.nodes.map { it.id })
            }
            val resting=remember(graph,grid,saved,width,height,nw,nh) {
                graph.nodes.associate { n ->
                    val point=restorePosition(saved[n.id] ?: grid.positions.getValue(n.id),width,height,nw,nh)
                    n.id to NodeRect(point.x,point.y,nw,nh)
                }
            }
            fun rect(id:String):NodeRect {
                val moved=dragging[id] ?: return resting.getValue(id)
                val point=restorePosition(moved,width,height,nw,nh)
                return NodeRect(point.x,point.y,nw,nh)
            }
            // Keep static segment geometry and original draw order. Only active
            // drag cells are observed by the base Canvas; marker cache is independent.
            val edgePlan=remember(graph,resting) { OrderedEdgeDrawPlan(graph.edges,resting) }
            val geometry=remember(graph,width,height,nw,nh) { EdgeGeometryCache() }
            Canvas(Modifier.fillMaxSize()) {
                val moved = dragging.movedPositions().mapValues { (_, position) ->
                    val point=restorePosition(position,width,height,nw,nh)
                    NodeRect(point.x,point.y,nw,nh)
                }
                edgePlan.draw(moved) { edge,line ->
                    val selectedEdge=edge.id in highlighted
                    drawLine(if(selectedEdge) colors.primary else colors.outline.copy(alpha=.65f),
                        Offset(line.start.x,line.start.y),Offset(line.end.x,line.end.y),
                        (if(selectedEdge) 3.dp else 1.dp).toPx())
                }
            }
            Canvas(Modifier.fillMaxSize()) {
                recorded.forEach { (id,event) ->
                    val edge=edgesById[id] ?: return@forEach
                    val line=geometry.segment(id,rect(edge.source),rect(edge.target))
                    val center=Offset((line.start.x+line.end.x)/2,(line.start.y+line.end.y)/2)
                    val color=when(event.state) {
                        PacketState.BLOCKED -> colors.error
                        PacketState.COMPLETED -> Color(0xFF54B995)
                        PacketState.RECEIVED -> Color(0xFF46A6DF)
                        PacketState.SENT -> Color(0xFFE0AD4F)
                        PacketState.QUEUED -> colors.onSurfaceVariant
                    }
                    val half=6.dp.toPx()
                    drawRect(colors.background,Offset(center.x-half-1,center.y-half-1),Size(2*half+2,2*half+2))
                    drawRect(color,Offset(center.x-half,center.y-half),Size(2*half,2*half))
                }
            }
            // Do not observe animation progress from the base Canvas. No graph-wide
            // geometry rebuild is necessary for a packet pulse.
            Canvas(Modifier.fillMaxSize()) {
                val event=marker() ?: return@Canvas
                val edge=edgesById[event.edgeId] ?: return@Canvas
                val line=geometry.segment(edge.id,rect(edge.source),rect(edge.target))
                val progress=pulseProgress()
                val fraction=if(event.state==PacketState.SENT) progress else .5f
                val center=Offset(line.start.x+(line.end.x-line.start.x)*fraction,
                    line.start.y+(line.end.y-line.start.y)*fraction)
                val color=if(event.state==PacketState.BLOCKED) colors.error else colors.primary
                drawCircle(color.copy(alpha=(1f-progress*.65f).coerceIn(0f,1f)),
                    radius=(if(event.state==PacketState.SENT) 5.dp else (5+5*progress).dp).toPx(),center=center)
            }
            graph.nodes.forEach { n -> key(n.id) {
                val active=selection=="node:${n.id}" || n.id in highlightedNodes
                val signal=if(showRecordedPackets && now!=Instant.EPOCH) moduleSignal(publishedStatuses[n.id],now) else MonitorSignal.UNKNOWN
                val nodeBorder=if(showRecordedPackets) signal.color else if(active) colors.primary else colors.outline
                val nodeShape=RoundedCornerShape(10.dp)
                val currentRect by rememberUpdatedState({rect(n.id)})
                Box(Modifier.offset { val r=rect(n.id); IntOffset(r.left.roundToInt(),r.top.roundToInt()) }
                    .size(108.dp,44.dp).clip(nodeShape).background(if(active) colors.primaryContainer else colors.surface)
                    .border(if(active || showRecordedPackets) 2.dp else 1.dp,nodeBorder,nodeShape)
                    .semantics { contentDescription="Nodo FM1 ${n.id}"; if(showRecordedPackets) stateDescription=signal.label }
                    .clickable(role=Role.Button){select("node:${n.id}")}
                    .pointerInput(n.id,dragging) {
                        detectDragGestures(onDragEnd={dragging.finish(n.id)?.let { currentMove(n.id,it) }},
                            onDragCancel={dragging.cancel(n.id)}) { change,delta ->
                            change.consume()
                            val r=currentRect()
                            dragPosition(Point(r.left,r.top),Point(delta.x,delta.y),width,height,nw,nh)
                                ?.let { dragging[n.id]=it }
                        }
                    },contentAlignment=Alignment.Center) {
                    Row(Modifier.padding(horizontal=5.dp),verticalAlignment=Alignment.CenterVertically,
                        horizontalArrangement=Arrangement.spacedBy(4.dp)) {
                        if(showRecordedPackets) Box(Modifier.size(8.dp).background(signal.color,RoundedCornerShape(50)))
                        Text(n.label,style=MaterialTheme.typography.labelMedium,maxLines=1,overflow=TextOverflow.Ellipsis)
                    }
                }
            } }
        }
    }
}

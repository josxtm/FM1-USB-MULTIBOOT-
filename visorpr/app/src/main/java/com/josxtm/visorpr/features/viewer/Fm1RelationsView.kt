package com.josxtm.visorpr.features.viewer

import android.content.res.Configuration
import androidx.compose.foundation.Canvas
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.adapters.fm1.Fm1ReadResult
import com.josxtm.visorpr.core.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.coroutines.CancellationException
import kotlin.math.roundToInt

@Composable
fun Fm1RelationsView(selection: String?, select: (String?) -> Unit, positions: RelationPositions,
    query: Fm1QueryState? = null, refresh: () -> Unit = {},
    setAuto:(Boolean)->Unit={}, setInterval:(Int)->Unit={}, finishAnimation:(Long)->Unit={},
    active:Boolean=false) {
    val context = LocalContext.current
    var error by remember { mutableStateOf(false) }
    val data by produceState<Fm1ReadResult?>(null,context,query == null) {
        value = null
        if(query != null) return@produceState
        error = false
        try { value = withContext(Dispatchers.IO) { Fm1HistoricalSource.load(context) } }
        catch (cancel: CancellationException) { throw cancel }
        catch (_: Exception) { error = true }
    }
    val result = if(query == null) data else query.snapshot?.result
    if(query != null && result == null) {
        Column(Modifier.fillMaxSize(),verticalArrangement=Arrangement.spacedBy(8.dp)) {
            Text("FM1 · consulta pública",style=MaterialTheme.typography.titleLarge)
            Text("Consulta una revisión concreta de fm1-dashboard-status. No es tráfico en directo.")
            Button(onClick=refresh,enabled=!query.loading) { Text("Consultar GitHub") }
            Fm1PollingControls(query,setAuto,setInterval)
            if(query.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
            if(query.message.isNotBlank()) Text(query.message)
        }
        return
    }
    if(result == null) {
        Text(if(error) "No se pudo leer el extracto FM1." else "Cargando extracto histórico FM1…")
        return
    }
    val graph = result.graph
    val orientation = if(LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE) "landscape" else "portrait"
    val positionScope = if(query == null) "fm1" else "fm1-current"
    LaunchedEffect(orientation,positionScope) { positions.load(orientation,positionScope) }
    val saved = positions.layout(orientation,positionScope)
    val highlighted = remember(graph,selection) { selectedFm1Edges(graph,selection) }
    val highlightedNodes = remember(graph, highlighted) { highlightedNodeIds(graph.edges, highlighted) }
    val edgesById = remember(graph) { graph.edges.associateBy { it.id } }
    val packets = remember(graph) { graph.events.map { it.packetId }.distinct().sorted() }
    var choosePacket by remember { mutableStateOf(false) }
    var showSources by remember { mutableStateOf(false) }
    val colors = MaterialTheme.colorScheme
    var marker by remember { mutableStateOf<PacketEvent?>(null) }
    val pulse=remember { Animatable(0f) }
    val batch=query?.batch
    LaunchedEffect(batch?.id,active) {
        marker=null
        if(batch != null && active) {
            try {
                for(event in batch.events) {
                    marker=event
                    pulse.snapTo(0f)
                    pulse.animateTo(1f,tween(650))
                }
            } finally { marker=null; finishAnimation(batch.id) }
        }
    }
    Column(Modifier.fillMaxSize(),verticalArrangement=Arrangement.spacedBy(4.dp)) {
        Text(if(query == null) "FM1 · Topología histórica" else "FM1 · Revisión consultada",style=MaterialTheme.typography.titleLarge)
        Text((if(query == null) "Sin conexión · 01/12/2026 04:14 UTC" else "Consulta UTC · ${query.snapshot?.observedAt}") +
            " · ${graph.nodes.size} nodos / ${graph.edges.size} aristas declaradas",style=MaterialTheme.typography.labelSmall)
        if(query != null) {
            Row(verticalAlignment=Alignment.CenterVertically) {
                TextButton(onClick=refresh,enabled=!query.loading) { Text("Actualizar") }
                Text("${graph.events.size} eventos registrados · no en directo",style=MaterialTheme.typography.labelSmall)
            }
            Fm1PollingControls(query,setAuto,setInterval)
            Text("Último chequeo correcto: ${query.snapshot?.checkedAt}",style=MaterialTheme.typography.labelSmall)
            if(query.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
            if(query.message.isNotBlank()) Text(query.message,color=colors.error,style=MaterialTheme.typography.labelSmall)
            if(query.newCount>0) Text("${query.newCount} nuevos registros detectados · aviso visual, no tránsito en tiempo real",style=MaterialTheme.typography.labelSmall)
            marker?.let { Text("${it.packetId} · ${it.state}",color=colors.primary,style=MaterialTheme.typography.labelSmall) }
        }
        Row(verticalAlignment=Alignment.CenterVertically) {
            Box {
                TextButton(onClick={choosePacket=true}) { Text("Paquetes registrados (${packets.size})") }
                DropdownMenu(expanded=choosePacket,onDismissRequest={choosePacket=false}) {
                    packets.forEach { id ->
                        DropdownMenuItem(text={Text(id,maxLines=2,overflow=TextOverflow.Ellipsis)},onClick={
                            select("packet:$id"); choosePacket=false
                        })
                    }
                }
            }
            TextButton(onClick={select(null)}) { Text("Limpiar selección") }
            TextButton(onClick={showSources=true}) { Text("Fuentes") }
        }
        if(showSources) {
            AlertDialog(onDismissRequest={showSources=false},
                title={Text("Cobertura de telemetría FM1")},
                text={
                    Column(Modifier.heightIn(max=320.dp).verticalScroll(rememberScrollState()),
                        verticalArrangement=Arrangement.spacedBy(8.dp)) {
                        Text("Mapa: " + (result.mapProtocol ?: "versión no indicada"))
                        Text("Estado del mapa: ${result.declaredTopologyStatus} · revisión ${graph.revision}")
                        Text("Contrato v1.3: referencia documental auditada el 02/12/2026; no es la versión del mapa ni una consulta en vivo.")
                        Text("Cobertura parcial: las fuentes no incluidas no acreditan actividad, pausa ni ausencia de trabajo.")
                        result.producerCoverage.forEach { source ->
                            Text("${source.producer} · " + (source.eventCount?.let { "$it registros" } ?: "fuente no disponible"),
                                style=MaterialTheme.typography.labelLarge)
                            Text(source.path + " · " + (source.blob ?: "sin blob observado"),
                                style=MaterialTheme.typography.labelSmall)
                        }
                    }
                },confirmButton={TextButton(onClick={showSources=false}) { Text("Cerrar") }})
        }
        if(saved == null) { Text("Recuperando posiciones…"); return@Column }
        val shape = RoundedCornerShape(14.dp)
        BoxWithConstraints(Modifier.weight(1f).fillMaxWidth().clip(shape).background(colors.surfaceVariant)
            .border(1.dp,colors.outline,shape).padding(6.dp)) {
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
                val dragging=remember(positionScope,graph.revision,orientation,width,height){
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
                // Base graph and transient marker have independent draw invalidations.
                val geometry=remember(graph,width,height,nw,nh) { EdgeGeometryCache() }
                Canvas(Modifier.fillMaxSize()) {
                    // Resting rectangles are cached; only moving endpoints need conversion.
                    for(edge in graph.edges) {
                        val line=geometry.segment(edge.id,rect(edge.source),rect(edge.target))
                        val selectedEdge=edge.id in highlighted
                        drawLine(if(selectedEdge) colors.primary else colors.outline.copy(alpha=.65f),
                            Offset(line.start.x,line.start.y),Offset(line.end.x,line.end.y),
                            (if(selectedEdge) 3.dp else 1.dp).toPx())
                    }
                }
                // Do not observe animation progress from the base Canvas. No graph-wide
                // geometry rebuild is necessary for a packet pulse.
                Canvas(Modifier.fillMaxSize()) {
                    val event=marker ?: return@Canvas
                    val edge=edgesById[event.edgeId] ?: return@Canvas
                    val line=geometry.segment(edge.id,rect(edge.source),rect(edge.target))
                    val progress=pulse.value
                    val fraction=if(event.state==PacketState.SENT) progress else .5f
                    val center=Offset(line.start.x+(line.end.x-line.start.x)*fraction,
                        line.start.y+(line.end.y-line.start.y)*fraction)
                    val color=if(event.state==PacketState.BLOCKED) colors.error else colors.primary
                    drawCircle(color.copy(alpha=(1f-progress*.65f).coerceIn(0f,1f)),
                        radius=(if(event.state==PacketState.SENT) 5.dp else (5+5*progress).dp).toPx(),center=center)
                }
                graph.nodes.forEach { n -> key(n.id) {
                    val active=selection=="node:${n.id}" || n.id in highlightedNodes
                    val nodeShape=RoundedCornerShape(10.dp)
                    val currentRect by rememberUpdatedState({rect(n.id)})
                    Box(Modifier.offset { val r=rect(n.id); IntOffset(r.left.roundToInt(),r.top.roundToInt()) }
                        .size(108.dp,44.dp).clip(nodeShape).background(if(active) colors.primaryContainer else colors.surface)
                        .border(if(active) 2.dp else 1.dp,if(active) colors.primary else colors.outline,nodeShape)
                        .semantics { contentDescription="Nodo FM1 ${n.id}" }
                        .clickable(role=Role.Button){select("node:${n.id}")}
                        .pointerInput(n.id,dragging) {
                            detectDragGestures(onDragEnd={dragging.finish(n.id)?.let { positions.move(orientation,n.id,it,positionScope) }},
                                onDragCancel={dragging.cancel(n.id)}) { change,delta ->
                                change.consume()
                                val r=currentRect()
                                dragging[n.id]=normalizePosition(Point(r.left+delta.x,r.top+delta.y),width,height,nw,nh)
                            }
                        },contentAlignment=Alignment.Center) {
                        Text(n.label,style=MaterialTheme.typography.labelMedium,maxLines=1,overflow=TextOverflow.Ellipsis)
                    }
                } }
            }
        }
        val history = remember(graph,selection) {
            if(selection?.startsWith("packet:")==true) graph.packetHistory(selection.removePrefix("packet:")) else emptyList()
        }
        Column(Modifier.heightIn(max=120.dp).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(3.dp)) {
            if(selection?.startsWith("packet:")==true) {
                Text("Recorrido observado · ${highlighted.size} aristas",color=colors.primary,style=MaterialTheme.typography.labelLarge)
                history.forEach { event -> Text("${event.at} · ${event.state} · ${event.edgeId}",style=MaterialTheme.typography.labelSmall) }
            } else if(selection?.startsWith("node:")==true) {
                Text("Nodo ${selection.removePrefix("node:")} · ${highlighted.size} relaciones declaradas",color=colors.primary)
            } else Text("Selecciona un nodo o paquete. Los avisos representan registros observados.",style=MaterialTheme.typography.labelSmall)
            Text("Fuente: ${graph.revision.take(12)} · mapa ${result.declaredTopologyStatus}",style=MaterialTheme.typography.labelSmall)
            positions.warning(orientation,positionScope)?.let { Text(it,color=colors.error) }
        }
    }
}

@Composable
private fun Fm1PollingControls(query:Fm1QueryState,setAuto:(Boolean)->Unit,setInterval:(Int)->Unit) {
    var expanded by remember { mutableStateOf(false) }
    Row(verticalAlignment=Alignment.CenterVertically) {
        Switch(checked=query.autoEnabled,onCheckedChange=setAuto)
        Text("Auto",modifier=Modifier.padding(horizontal=4.dp),style=MaterialTheme.typography.labelSmall)
        Box {
            TextButton(onClick={expanded=true}) { Text("${query.intervalSeconds/60} min") }
            DropdownMenu(expanded=expanded,onDismissRequest={expanded=false}) {
                fm1PollingIntervals.forEach { seconds ->
                    DropdownMenuItem(text={Text("${seconds/60} min")},onClick={setInterval(seconds);expanded=false})
                }
            }
        }
    }
}

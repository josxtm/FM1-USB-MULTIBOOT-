package com.josxtm.visorpr.features.viewer

import android.content.res.Configuration
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.adapters.fm1.Fm1ReadResult
import com.josxtm.visorpr.core.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.coroutines.CancellationException

@Composable
fun Fm1RelationsView(selection: String?, select: (String?) -> Unit, positions: RelationPositions,
    query: Fm1QueryState? = null, refresh: () -> Unit = {},
    setAuto:(Boolean)->Unit={}, setInterval:(Int)->Unit={}, finishAnimation:(Long)->Unit={},
    active:Boolean=false,immersive:Boolean=false) {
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
            Text("Esperando la revisión publicada de FM1. No es tráfico en directo.")
            Fm1Freshness(query,monitorNow())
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
    val now=monitorNow()
    val published=if(query==null) emptyMap() else result.moduleStatuses
    val orientation = if(LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE) "landscape" else "portrait"
    val positionScope = if(query == null) "fm1" else "fm1-current"
    LaunchedEffect(orientation,positionScope) { positions.load(orientation,positionScope) }
    val saved = positions.layout(orientation,positionScope)
    val highlighted = remember(graph,selection) { selectedFm1Edges(graph,selection) }
    val packets = remember(graph) { graph.events.map { it.packetId }.distinct().sorted() }
    var choosePacket by remember { mutableStateOf(false) }
    var showSources by remember { mutableStateOf(false) }
    var showDetail by remember { mutableStateOf(false) }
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
        if(!immersive) {
        Text(if(query == null) "FM1 · Topología histórica" else "FM1 · Estado publicado",style=MaterialTheme.typography.titleLarge)
        if(query==null) Text("Sin conexión · 01/12/2026 04:14 UTC · ${graph.nodes.size} nodos / ${graph.edges.size} aristas declaradas",style=MaterialTheme.typography.labelSmall)
        if(query != null) {
            Row(verticalAlignment=Alignment.CenterVertically) {
                TextButton(onClick=refresh,enabled=!query.loading) { Text("Actualizar") }
                Text("${graph.events.size} registros",style=MaterialTheme.typography.labelSmall)
            }
            val checked=query.snapshot?.checkedAt
            Text(if(checked==null) "Sin consulta" else "Consulta: ${fm1AgeLabel(checked,now)}",
                color=if(checked==null || fm1AgeSeconds(checked,now)>75) colors.error else colors.primary,
                style=MaterialTheme.typography.labelSmall)
            if(query.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
            if(query.message.isNotBlank()) Text("Consulta pendiente · ver Fuentes",color=colors.error,style=MaterialTheme.typography.labelSmall)
        }
        Row(verticalAlignment=Alignment.CenterVertically) {
            Box {
                TextButton(onClick={choosePacket=true}) { Text("Paquetes registrados (${packets.size})") }
                DropdownMenu(expanded=choosePacket,onDismissRequest={choosePacket=false}) {
                    packets.forEach { id ->
                        val last=graph.packetHistory(id).lastOrNull()
                        val edge=graph.edges.firstOrNull { it.id==last?.edgeId }
                        DropdownMenuItem(text={Column {
                            Text(id,maxLines=2,overflow=TextOverflow.Ellipsis)
                            if(last!=null) Text("${edge?.source ?: "?"} → ${edge?.target ?: "?"} · ${packetLabel(last.state)}",
                                style=MaterialTheme.typography.labelMedium)
                            if(last!=null) Text("Hace ${fm1AgeLabel(last.at,now)}",style=MaterialTheme.typography.labelSmall)
                        }},onClick={select("packet:$id"); choosePacket=false; if(query!=null) showDetail=true})
                    }
                }
            }
            TextButton(onClick={select(null)}) { Text("Limpiar selección") }
            TextButton(onClick={showSources=true}) { Text("Fuentes") }
        }
        }
        if(showSources && !immersive) {
            AlertDialog(onDismissRequest={showSources=false},
                title={Text("Cobertura de telemetría FM1")},
                text={
                    Column(Modifier.heightIn(max=320.dp).verticalScroll(rememberScrollState()),
                        verticalArrangement=Arrangement.spacedBy(8.dp)) {
                        if(query!=null) {
                            Fm1Freshness(query,now)
                            Fm1PollingControls(query,setAuto,setInterval)
                        }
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
        Fm1GraphCanvas(graph, selection, { id -> select(id); if(id!=null && (query!=null || immersive)) showDetail=true }, saved, positionScope, orientation,
            onMove = { id, point -> positions.move(orientation,id,point,positionScope) },
            modifier = Modifier.weight(1f),
            marker = { marker }, pulseProgress = { pulse.value },
            publishedStatuses=published,now=now,showRecordedPackets=true,immersive=immersive)
        val history = remember(graph,selection) {
            if(selection?.startsWith("packet:")==true) graph.packetHistory(selection.removePrefix("packet:")) else emptyList()
        }
        val detail:@Composable ()->Unit = {
        Column(Modifier.heightIn(max=400.dp).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(3.dp)) {
            if(selection?.startsWith("packet:")==true) {
                Text("Recorrido observado · ${highlighted.size} aristas",color=colors.primary,style=MaterialTheme.typography.labelLarge)
                history.forEach { event ->
                    Text("${event.at} · ${event.state} · ${event.edgeId}",style=MaterialTheme.typography.labelSmall)
                    val edge=graph.edges.firstOrNull { it.id==event.edgeId }
                    Text("${edge?.source ?: "?"} → ${edge?.target ?: "?"} · ${packetLabel(event.state)} · hace ${fm1AgeLabel(event.at,now)}",
                        style=MaterialTheme.typography.labelMedium)
                }
            } else if(selection?.startsWith("node:")==true) {
                val id=selection.removePrefix("node:")
                Text("Nodo $id · ${highlighted.size} relaciones declaradas",color=colors.primary)
                if(query!=null) Fm1ModuleDetails(published[id],now)
            } else Text("Selecciona un nodo o paquete. Los avisos representan registros observados.",style=MaterialTheme.typography.labelSmall)
            Text("Cuadrados en cables: últimos registros por conexión, no tráfico en directo.",style=MaterialTheme.typography.labelSmall)
            Text("Fuente: ${graph.revision.take(12)} · mapa ${result.declaredTopologyStatus}",style=MaterialTheme.typography.labelSmall)
            positions.warning(orientation,positionScope)?.let { Text(it,color=colors.error) }
        }
        }
        if(showDetail && selection!=null) {
            AlertDialog(onDismissRequest={showDetail=false},title={Text("Ficha")},
                text={detail()},confirmButton={TextButton(onClick={showDetail=false}) { Text("Cerrar") }})
        } else if(query==null && !immersive) {
            Box(Modifier.heightIn(max=120.dp)) { detail() }
        }
    }
}

@Composable
internal fun Fm1PollingControls(query:Fm1QueryState,setAuto:(Boolean)->Unit,setInterval:(Int)->Unit) {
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

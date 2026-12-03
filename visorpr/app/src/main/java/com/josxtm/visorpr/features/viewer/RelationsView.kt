package com.josxtm.visorpr.features.viewer

import android.content.res.Configuration
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.TextButton
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.core.*
import kotlin.math.roundToInt

@Composable
fun RelationsView(pr: SamplePr, selected: String, select: (String) -> Unit, positions: RelationPositions,
    sessionLayouts: MutableMap<String,Map<String,NormalizedPosition>>? = null,
    immersive:Boolean=false,signal:MonitorSignal=MonitorSignal.UNKNOWN,
    prDetails:(@Composable ()->Unit)?=null) {
    val graph = remember(pr) { pr.relations() }
    val orientation = if (LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE)
        "landscape" else "portrait"
    LaunchedEffect(orientation,sessionLayouts == null) { if (sessionLayouts == null) positions.load(orientation) }
    val saved = if (sessionLayouts == null) positions.layout(orientation) else sessionLayouts[orientation] ?: emptyMap()
    val colors = MaterialTheme.colorScheme
    val detail = when (selected) {
        pr.headId -> "Rama de origen · ${pr.head}"
        pr.baseId -> "Rama de destino · ${pr.base}"
        else -> "PR #${pr.number} · ${pr.title}"
    }
    var detailOpen by remember { mutableStateOf(false) }
    val onNode:(String)->Unit = { id -> select(id); if(immersive || (id==pr.prId && prDetails!=null)) detailOpen=true }
    Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(if(immersive) 0.dp else 6.dp)) {
        if(!immersive) Text("Relaciones · PR #${pr.number}", style = MaterialTheme.typography.titleLarge)
        if (saved == null) {
            Text("Recuperando posiciones…")
            return@Column
        }
        val shell = RoundedCornerShape(18.dp)
        val frame=if(immersive) Modifier.background(colors.surfaceVariant) else
            Modifier.clip(shell).background(colors.surfaceVariant).border(1.dp,colors.outline,shell).padding(6.dp)
        BoxWithConstraints(Modifier.weight(1f).fillMaxWidth().then(frame)) {
            val horizontal = maxWidth >= 350.dp
            // When the keyboard or split screen leaves too little room, expose all three
            // objects as a scrollable list with the same selection and evidence.
            if (maxWidth < 104.dp || maxHeight < (if (horizontal) 58.dp else 156.dp)) {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    graph.nodes.forEach { node ->
                        Text(node.label, Modifier.clickable { onNode(node.id) }.padding(12.dp))
                    }
                }
            } else {
                val density = LocalDensity.current
                val width = with(density) { maxWidth.toPx() }
                val height = with(density) { maxHeight.toPx() }
                val nodeWidth = with(density) { 100.dp.toPx() }
                val nodeHeight = with(density) { 48.dp.toPx() }
                key(pr.number, orientation, width, height) {
                    val dragging = remember(graph) { NodeDragPositions(graph.nodes.map { it.id }) }
                    val defaults = if (horizontal)
                        listOf(NormalizedPosition(0f,.5f), NormalizedPosition(.5f,.5f), NormalizedPosition(1f,.5f))
                    else listOf(NormalizedPosition(.5f,0f), NormalizedPosition(.5f,.5f), NormalizedPosition(.5f,1f))
                    val initial = remember(graph, horizontal) { graph.nodes.mapIndexed { i, n -> n.id to defaults[i] }.toMap() }
                    val resting = remember(graph,initial,saved,width,height,nodeWidth,nodeHeight) {
                        graph.nodes.associate { n ->
                            val point=restorePosition(saved[n.id] ?: initial.getValue(n.id),
                                width,height,nodeWidth,nodeHeight)
                            n.id to NodeRect(point.x,point.y,nodeWidth,nodeHeight)
                        }
                    }
                    fun rect(id: String): NodeRect {
                        val moved=dragging[id] ?: return resting.getValue(id)
                        val point = restorePosition(moved,width,height,nodeWidth,nodeHeight)
                        return NodeRect(point.x, point.y, nodeWidth, nodeHeight)
                    }
                    Canvas(Modifier.fillMaxSize()) {
                        for (edge in graph.edges) {
                            val source = rect(edge.source)
                            val target = rect(edge.target)
                            val a = edgeAnchor(source, target.center)
                            val b = edgeAnchor(target, source.center)
                            drawLine(colors.primary, Offset(a.x, a.y), Offset(b.x, b.y), 2.dp.toPx())
                        }
                    }
                    graph.nodes.forEach { node -> key(node.id) {
                        val active = selected == node.id
                        val shape = RoundedCornerShape(12.dp)
                        val currentRect by rememberUpdatedState({ rect(node.id) })
                        Box(Modifier.offset {
                            val p = rect(node.id)
                            IntOffset(p.left.roundToInt(), p.top.roundToInt())
                        }.size(100.dp, 48.dp).clip(shape)
                            .background(if (active) colors.primaryContainer else colors.surface)
                            .border(if (active || node.id==pr.prId) 2.dp else 1.dp,
                                if(node.id==pr.prId) signal.color else if(active) colors.primary else colors.outline,shape)
                            .semantics { contentDescription = when (node.id) {
                                pr.headId -> "Rama de origen ${pr.head}"
                                pr.baseId -> "Rama de destino ${pr.base}"
                                else -> node.label
                            }; if(node.id==pr.prId) stateDescription=signal.label }
                            .clickable(role = Role.Button) { onNode(node.id) }
                            .pointerInput(node.id,dragging) {
                                detectDragGestures(
                                    onDragEnd = {
                                        dragging.finish(node.id)?.let { point ->
                                            if (sessionLayouts == null) positions.move(orientation,node.id,point)
                                            else sessionLayouts[orientation] = (sessionLayouts[orientation] ?: emptyMap()) + (node.id to point)
                                        }
                                    },
                                    onDragCancel = { dragging.cancel(node.id) }
                                ) { change, delta ->
                                    change.consume()
                                    val p = currentRect()
                                    dragPosition(Point(p.left,p.top),Point(delta.x,delta.y),
                                        width,height,nodeWidth,nodeHeight)?.let { dragging[node.id]=it }
                                }
                            }, contentAlignment = Alignment.Center) {
                            Text(node.label, style = MaterialTheme.typography.labelLarge)
                        }
                    } }
                }
            }
        }
        if(!immersive && prDetails==null) Text(detail, style = MaterialTheme.typography.bodyMedium, maxLines = 3,
            overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
        if (!immersive && sessionLayouts == null) positions.warning(orientation)?.let { Text(it, color = colors.error) }
        if(detailOpen) AlertDialog(onDismissRequest={detailOpen=false},title={Text("Ficha")},
            text={Column(Modifier.heightIn(max=400.dp).verticalScroll(rememberScrollState())) {
                Text(detail)
                if(selected==pr.prId) prDetails?.invoke()
            }},confirmButton={TextButton(onClick={detailOpen=false}) { Text("Cerrar") }})
    }
}

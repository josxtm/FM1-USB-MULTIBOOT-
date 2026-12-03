package com.josxtm.visorpr.features.viewer

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.ui.Alignment
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.adapters.fm1.Fm1ModuleStatus
import com.josxtm.visorpr.core.PacketEvent
import com.josxtm.visorpr.core.PacketState
import java.time.Instant
import java.time.Duration
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import kotlinx.coroutines.delay

fun fm1AgeSeconds(at:Instant,now:Instant):Long=Duration.between(at,now).seconds.coerceAtLeast(0)
fun fm1AgeLabel(at:Instant,now:Instant):String {
    val s=fm1AgeSeconds(at,now)
    return when { s<60 -> "${s} s"; s<3600 -> "${s/60} min"; s<86400 -> "${s/3600} h"; else -> "${s/86400} d" }
}
fun fm1StateLabel(state:String):String=when(state.lowercase(java.util.Locale.ROOT)) {
    "in_progress","running" -> "En progreso"
    "success","completed","done" -> "Completado"
    "waiting" -> "En espera"
    "paused" -> "Pausado"
    "blocked" -> "Bloqueado"
    "failed","error","failure" -> "Error"
    "review","in_review" -> "En revisión"
    else -> "Desconocido"
}
fun fm1StatusLabel(status:Fm1ModuleStatus?,now:Instant):String=when {
    status==null -> "Sin estado"
    fm1AgeSeconds(status.updatedAt,now)>60 -> "Antiguo · ${fm1AgeLabel(status.updatedAt,now)}"
    else -> fm1StateLabel(status.publishedState)+" · "+fm1AgeLabel(status.updatedAt,now)
}
fun packetLabel(state:PacketState):String=when(state) {
    PacketState.SENT -> "Enviado"
    PacketState.RECEIVED -> "Recibido"
    PacketState.COMPLETED -> "Completado"
    PacketState.BLOCKED -> "Bloqueado"
    PacketState.QUEUED -> "En cola"
}
fun latestPacketEdges(events:List<PacketEvent>):Map<String,PacketEvent> =
    events.groupBy { it.edgeId }.mapValues { (_,records) ->
        records.maxWithOrNull(compareBy<PacketEvent> { it.at }.thenBy { it.id })!!
    }
@Composable internal fun monitorNow():Instant {
    val now by produceState(Instant.now()) { while(true) { value=Instant.now(); delay(5_000) } }
    return now
}
private val localTime=DateTimeFormatter.ofPattern("dd/MM HH:mm:ss").withZone(ZoneId.of("Europe/Madrid"))
@Composable internal fun Fm1Freshness(query:Fm1QueryState,now:Instant) {
    val checked=query.snapshot?.checkedAt
    Text(if(checked==null) "Sin consulta verificada" else "Consulta GitHub: hace ${fm1AgeLabel(checked,now)} · ${localTime.format(checked)}",
        color=if(checked==null || fm1AgeSeconds(checked,now)>75) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.primary,
        style=MaterialTheme.typography.labelMedium)
    Text("Consulta y fecha del módulo son distintas.",style=MaterialTheme.typography.labelSmall)
    query.retryAt?.let { if(it.isAfter(now)) Text("Límite GitHub · reintento desde ${localTime.format(it)}",color=MaterialTheme.colorScheme.error,style=MaterialTheme.typography.labelSmall) }
    if(query.message.isNotBlank()) Text(query.message,color=MaterialTheme.colorScheme.error,style=MaterialTheme.typography.labelSmall)
}
@Composable internal fun Fm1ModuleDetails(status:Fm1ModuleStatus?,now:Instant) {
    if(status==null) { Text("Sin estado publicado.",style=MaterialTheme.typography.bodySmall); return }
    Text("Último estado declarado: ${fm1StateLabel(status.publishedState)} · hace ${fm1AgeLabel(status.updatedAt,now)}",
        color=if(fm1AgeSeconds(status.updatedAt,now)>60) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.primary)
    Text("Publicado: ${localTime.format(status.updatedAt)} · fuente ${status.sourceBlob.take(12)}",style=MaterialTheme.typography.labelSmall)
    if(status.stage.isNotBlank()) Text(status.stage,style=MaterialTheme.typography.titleSmall)
    if(status.summary.isNotBlank()) Text(status.summary,style=MaterialTheme.typography.bodySmall)
    status.blockers.forEach { Text("Bloqueo: $it",style=MaterialTheme.typography.bodySmall,color=MaterialTheme.colorScheme.error) }
    if(status.nextStep.isNotBlank()) Text("Siguiente: ${status.nextStep}",style=MaterialTheme.typography.bodySmall)
}
@Composable internal fun Fm1ModuleAgenda(query:Fm1QueryState,refresh:()->Unit,setAuto:(Boolean)->Unit,setInterval:(Int)->Unit) {
    val now=monitorNow()
    val result=query.snapshot?.result
    var detailId by remember { mutableStateOf<String?>(null) }
    detailId?.let { id ->
        AlertDialog(onDismissRequest={detailId=null},title={Text(id)},text={
            Column(Modifier.heightIn(max=400.dp).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(4.dp)) {
                Fm1ModuleDetails(result?.moduleStatuses?.get(id),now)
                Fm1Freshness(query,now)
            }
        },confirmButton={TextButton(onClick={detailId=null}) { Text("Cerrar") }})
    }
    Column(Modifier.fillMaxSize(),verticalArrangement=Arrangement.spacedBy(4.dp)) {
        Row { Text("Agenda FM1",Modifier.weight(1f),style=MaterialTheme.typography.titleLarge)
            TextButton(onClick=refresh,enabled=!query.loading) { Text("Actualizar") } }
        Fm1Freshness(query,now)
        Fm1PollingControls(query,setAuto,setInterval)
        if(query.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
        if(result==null) Text("Esperando datos publicados de GitHub.")
        else {
            val ids=(result.graph.nodes.map { it.id }+result.moduleStatuses.keys).distinct().sorted()
            LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(6.dp)) {
                items(ids,key={it}) { id ->
                    val signal=moduleSignal(result.moduleStatuses[id],now)
                    Card(Modifier.fillMaxWidth().clickable { detailId=id }) {
                        Row(Modifier.padding(12.dp),verticalAlignment=Alignment.CenterVertically,
                            horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                            Box(Modifier.size(10.dp).background(signal.color,CircleShape))
                            Text(id,Modifier.weight(1f),style=MaterialTheme.typography.titleMedium)
                            Text(signal.label,color=signal.color,style=MaterialTheme.typography.labelMedium)
                        }
                    }
                }
            }
        }
    }
}

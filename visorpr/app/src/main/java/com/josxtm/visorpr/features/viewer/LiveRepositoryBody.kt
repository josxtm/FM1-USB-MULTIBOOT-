package com.josxtm.visorpr.features.viewer

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.clickable
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.core.*
import com.josxtm.visorpr.features.repositories.RepositoryAccessState

@Composable
fun LiveRepositoryBody(state:RepositoryAccessState,screen:FeedbackScreen,positions:RelationPositions,
    navigate:(FeedbackScreen)->Unit,openRepositories:()->Unit,refresh:()->Unit,
    requestChecks:(Int)->Unit,exit:()->Unit,selectedNumber:Int?,selectNumber:(Int)->Unit,
    selectedNode:String?,selectNode:(String)->Unit,feedbackEnabled:Boolean,immersive:Boolean=false) {
    val snapshot = authorizedSnapshot(state)
    val workspace = authorizedWorkspace(state)
    val context = LocalContext.current
    val now=monitorNow()
    Column(Modifier.fillMaxSize().padding(if(immersive) 0.dp else 10.dp),verticalArrangement=Arrangement.spacedBy(if(immersive) 0.dp else 6.dp)) {
        if(!immersive) {
        Row(verticalAlignment=Alignment.CenterVertically) {
            Text("Consulta GitHub · solo lectura",modifier=Modifier.weight(1f),color=MaterialTheme.colorScheme.primary,
                style=MaterialTheme.typography.labelMedium)
            TextButton(onClick=openRepositories){Text("Repositorios")}
        }
        Row(verticalAlignment=Alignment.CenterVertically) {
            TextButton(onClick=exit){Text("Volver a muestra histórica")}
            TextButton(enabled=state.connected && state.selectedId!=null && !state.pullLoading && !state.loading && !state.monitorLoading,onClick=refresh){Text("Actualizar")}
        }
        Text("Auto · 1 min",style=MaterialTheme.typography.labelSmall)
        state.monitorRetryAt?.takeIf { it.isAfter(now) }?.let {
            Text("Límite GitHub · reintento pendiente",color=MaterialTheme.colorScheme.error,style=MaterialTheme.typography.labelSmall)
        }
        if(state.pullLoading || state.loading || state.monitorLoading) LinearProgressIndicator(Modifier.fillMaxWidth())
        if(state.pullMessage.isNotBlank()) Text(state.pullMessage,style=MaterialTheme.typography.bodySmall)
        }
        if(snapshot == null || workspace == null) {
            Text(if(!state.connected) "Sesión cerrada o caducada. Conecta GitHub." else "Consulta las PR del repositorio seleccionado.",style=MaterialTheme.typography.bodyMedium)
            return@Column
        }
        if(!immersive) {
        Text(snapshot.repository.fullName,style=MaterialTheme.typography.titleMedium)
        Text("Cuenta: @${state.account?.login.orEmpty()}",style=MaterialTheme.typography.labelSmall)
        Text("PR: ${fm1AgeLabel(snapshot.observedAt,now)} · checks ${state.checksByPull.size}/${snapshot.pulls.size}"+if(snapshot.moreAvailable) " · listado parcial" else "",
            style=MaterialTheme.typography.labelSmall)
        }
        if(snapshot.pulls.isEmpty()) {
            Text("No hay PR en la consulta.")
            return@Column
        }
        val selected = snapshot.pulls.firstOrNull { it.number == selectedNumber } ?: snapshot.pulls.first()
        val model = remember(snapshot,selected) { liveGraphPr(snapshot,selected) }
        val node = selectedNode?.takeIf { it in setOf(model.prId,model.headId,model.baseId) } ?: model.prId
        // Never save branch names or IDs for an authorized repository in the offline Room layout.
        val sessionPositions = remember(workspace,selected.number,selected.headSha) {
            mutableStateMapOf<String,Map<String,NormalizedPosition>>()
        }
        var linkError by remember(workspace,selected.number) { mutableStateOf(false) }
        if(screen == FeedbackScreen.RELATIONS) {
            if(!immersive) Text("Relación de ramas declarada por la PR · no representa tráfico",style=MaterialTheme.typography.labelSmall)
            Box(Modifier.weight(1f)) {
                RelationsView(model,node,selectNode,positions,sessionPositions,immersive=immersive,
                    signal=prSignal(selected,checksForPull(state,selected),now),prDetails={
                        Text("HEAD ${selected.headSha.take(12)}")
                        Text("Último cambio PR: ${selected.updatedAt}")
                        Text("Antigüedad: ${fm1AgeLabel(selected.updatedAt,now)}")
                        val checks=checksForPull(state,selected)
                        Text(observedChecksLabel(checks))
                        checks?.runs?.forEach { run -> Text("${run.name} · ${run.status} · ${run.conclusion ?: "sin conclusión"}") }
                        Text("Revisión, protección de rama y fusión: no determinadas.")
                        TextButton(enabled=!state.checkLoading && !state.monitorLoading,onClick={requestChecks(selected.number)}) { Text("Consultar checks") }
                        TextButton(onClick={linkError=runCatching { context.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse(model.url))) }.isFailure}) { Text("Abrir PR en GitHub") }
                        if(linkError) Text("No se pudo abrir el navegador.",color=MaterialTheme.colorScheme.error)
                    })
            }
        } else {
            LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(8.dp)) {
                items(snapshot.pulls,key={it.number}) { pull ->
                    val active=pull.number == selected.number
                    Surface(shape=MaterialTheme.shapes.medium,color=if(active) MaterialTheme.colorScheme.surfaceVariant else MaterialTheme.colorScheme.surface) {
                        Column(Modifier.fillMaxWidth().padding(10.dp)) {
                            Column(Modifier.fillMaxWidth().clickable { selectNumber(pull.number) }) {
                                val status=when(pull.lifecycle) {
                                    PrLifecycle.OPEN->"Abierta"; PrLifecycle.DRAFT->"Borrador"
                                    PrLifecycle.CLOSED->"Cerrada"; PrLifecycle.MERGED->"Fusionada"; else->"Desconocida"
                                }
                                val signal=prSignal(pull,checksForPull(state,pull),now)
                                Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                                    Box(Modifier.size(10.dp).background(signal.color,CircleShape))
                                    Text("#${pull.number} · $status",color=signal.color)
                                    Text(signal.label,style=MaterialTheme.typography.labelSmall,color=signal.color)
                                }
                                Text(pull.title,style=MaterialTheme.typography.titleMedium,maxLines=1,
                                    overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                            }
                            if(active) {
                                Text("${model.head} → ${model.base}",style=MaterialTheme.typography.bodySmall)
                                Text("HEAD ${pull.headSha.take(12)} · ${pull.updatedAt}",style=MaterialTheme.typography.labelSmall)
                                val checks=checksForPull(state,pull)
                                Text(observedChecksLabel(checks),style=MaterialTheme.typography.labelMedium)
                                if(state.checkLoading) LinearProgressIndicator(Modifier.fillMaxWidth())
                                TextButton(enabled=!state.checkLoading && !state.monitorLoading,onClick={requestChecks(pull.number)}) { Text("Consultar checks") }
                                checks?.let {
                                    Text("Observados: ${it.observedAt}",style=MaterialTheme.typography.labelSmall)
                                    it.runs.forEach { run -> Text("${run.name} · ${run.status} · ${run.conclusion ?: "sin conclusión"}",style=MaterialTheme.typography.labelSmall) }
                                }
                                Text("Revisión, protección de rama y validación: no determinadas.",style=MaterialTheme.typography.labelSmall)
                                TextButton(onClick={navigate(FeedbackScreen.RELATIONS)}) { Text("Ver relaciones") }
                                TextButton(onClick={
                                    linkError=runCatching { context.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse(model.url))) }.isFailure
                                }){Text("Abrir PR en GitHub")}
                                if(linkError) Text("No se pudo abrir el navegador.",color=MaterialTheme.colorScheme.error)
                            }
                        }
                    }
                }
            }
        }
    }
}

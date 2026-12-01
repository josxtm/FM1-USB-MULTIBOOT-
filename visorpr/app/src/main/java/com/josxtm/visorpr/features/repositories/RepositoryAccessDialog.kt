package com.josxtm.visorpr.features.repositories

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import com.josxtm.visorpr.core.github.filterRepositories
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import com.josxtm.visorpr.core.github.PullSnapshot
import com.josxtm.visorpr.core.github.PullChecks
import com.josxtm.visorpr.core.PrLifecycle
import com.josxtm.visorpr.core.github.validClientId

@Composable
fun RepositoryAccessDialog(vm:RepositoryAccessViewModel,onOpenViewer:()->Unit = {},onClose:()->Unit) {
    val state by vm.state.collectAsState()
    val context=LocalContext.current
    var clientId by remember { mutableStateOf("") }
    var query by remember { mutableStateOf("") }
    var browserError by remember { mutableStateOf(false) }
    val close={vm.dismiss();onClose()}
    Dialog(onDismissRequest=close) {
        Surface(shape=MaterialTheme.shapes.large) {
            Column(Modifier.fillMaxWidth().heightIn(max=600.dp).verticalScroll(rememberScrollState()).padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Text("Repositorios GitHub",modifier=Modifier.weight(1f),style=MaterialTheme.typography.titleLarge)
                    TextButton(onClick=close){Text("Cerrar")}
                }
                Text("Directorio y PR de solo lectura. Abre el visor del repositorio para consultar Agenda y Relaciones.")
                if(!state.connected && state.userCode==null) {
                    OutlinedTextField(clientId,{clientId=it},label={Text("Client ID público")},singleLine=true,
                        enabled=!state.loading,modifier=Modifier.fillMaxWidth())
                    Text("Usa una GitHub App propia, con Device Flow habilitado y permisos de lectura. No introduzcas contraseña, token ni Client Secret.",style=MaterialTheme.typography.bodySmall)
                    Button(enabled=!state.loading && validClientId(clientId.trim()),onClick={vm.connect(clientId.trim())}) {Text("Conectar GitHub")}
                }
                state.userCode?.let { code ->
                    Text("Código de autorización",style=MaterialTheme.typography.labelMedium)
                    Text(code,style=MaterialTheme.typography.headlineMedium)
                    Button(onClick={
                        browserError=runCatching { context.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse("https://github.com/login/device"))) }.isFailure
                    }) {Text("Abrir GitHub")}
                    if(browserError) Text("Abre github.com/login/device en un navegador.")
                    TextButton(onClick=vm::disconnect){Text("Cancelar autorización")}
                }
                if(state.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
                state.account?.let { Text("Cuenta verificada: @${it.login}",style=MaterialTheme.typography.labelMedium) }
                if(state.message.isNotBlank()) Text(state.message,style=MaterialTheme.typography.bodySmall)
                if(state.connected && state.pullSnapshot==null) {
                    OutlinedTextField(query,{query=it},label={Text("Buscar repositorio")},singleLine=true,modifier=Modifier.fillMaxWidth())
                    LazyColumn(Modifier.heightIn(max=270.dp)) {
                        items(filterRepositories(state.repositories,query,state.favorites),key={it.id}) { repo ->
                            Row(verticalAlignment=Alignment.CenterVertically) {
                                RadioButton(selected=state.selectedId==repo.id,onClick={vm.select(repo.id)},enabled=!state.loading)
                                Column(Modifier.weight(1f)) {
                                    Text(repo.fullName,style=MaterialTheme.typography.bodyMedium)
                                    Text((if(repo.private)"Privado" else "Público")+(if(repo.archived)" · archivado" else ""),style=MaterialTheme.typography.labelSmall)
                                }
                                TextButton(onClick={vm.favorite(repo.id)}){Text(if(repo.id in state.favorites)"★" else "☆")}
                            }
                        }
                    }
                    state.repositories.firstOrNull { it.id==state.selectedId }?.let {
                        Text("Seleccionado: ${it.fullName}",color=MaterialTheme.colorScheme.primary)
                        Button(enabled=!state.loading && !state.pullLoading,onClick=vm::readPulls) { Text("Consultar PR") }
                    }
                    Row {
                        TextButton(enabled=!state.loading,onClick=vm::refresh){Text("Actualizar")}
                        TextButton(onClick=vm::disconnect){Text("Cerrar sesión local")}
                    }
                    Text("Sesión temporal en memoria. Al reiniciar el proceso se pierde la conexión.",style=MaterialTheme.typography.labelSmall)
                }
                if(state.pullLoading || state.checkLoading) LinearProgressIndicator(Modifier.fillMaxWidth())
                if(state.pullMessage.isNotBlank()) Text(state.pullMessage,color=MaterialTheme.colorScheme.onSurfaceVariant)
                state.pullSnapshot?.let { snapshot ->
                    Button(enabled=state.connected && !state.loading && !state.pullLoading &&
                        state.selectedId==snapshot.repository.id,onClick=onOpenViewer) { Text("Abrir en Agenda y Relaciones") }
                    PullDirectoryPreview(snapshot,state.checks,state.checkLoading,vm::readChecks,vm::closePulls)
                }
            }
        }
    }
}

@Composable
private fun PullDirectoryPreview(snapshot:PullSnapshot,checks:PullChecks?,busy:Boolean,onChecks:(Int)->Unit,onBack:()->Unit) {
    Text(snapshot.repository.fullName,style=MaterialTheme.typography.titleMedium)
    Text("Consulta GitHub · ${snapshot.observedAt}",style=MaterialTheme.typography.labelSmall)
    Text(if(snapshot.moreAvailable) "50 PR recientes; hay más resultados." else "${snapshot.pulls.size} PR recuperadas.",style=MaterialTheme.typography.labelSmall)
    TextButton(onClick=onBack){Text("Volver a repositorios")}
    LazyColumn(Modifier.heightIn(max=300.dp),verticalArrangement=Arrangement.spacedBy(6.dp)) {
        items(snapshot.pulls,key={it.number}) { pull ->
            Surface(color=MaterialTheme.colorScheme.surfaceVariant,shape=MaterialTheme.shapes.medium) {
                Column(Modifier.fillMaxWidth().padding(8.dp)) {
                    Text("#${pull.number} · "+when(pull.lifecycle) {
                        PrLifecycle.OPEN->"Abierta"; PrLifecycle.DRAFT->"Borrador"
                        PrLifecycle.MERGED->"Fusionada"; PrLifecycle.CLOSED->"Cerrada"; else->"Desconocida"
                    },color=MaterialTheme.colorScheme.primary)
                    Text(pull.title,style=MaterialTheme.typography.bodyMedium)
                    Text("${pull.head} → ${pull.base} · ${pull.headSha.take(12)}",style=MaterialTheme.typography.labelSmall)
                    TextButton(enabled=!busy,onClick={onChecks(pull.number)}){Text("Consultar checks de este commit")}
                    if(checks?.number==pull.number && checks.headSha==pull.headSha) {
                        Text(if(checks.moreAvailable) "Checks parciales" else "Checks recuperados",style=MaterialTheme.typography.labelMedium)
                        if(checks.runs.isEmpty()) Text("Sin checks observados; CI indeterminado.")
                        checks.runs.forEach { run -> Text("${run.name} · ${run.status} · ${run.conclusion ?: "sin conclusión"}",style=MaterialTheme.typography.labelSmall) }
                        Text("Estos checks no acreditan aprobación, protección de rama ni validación física.",style=MaterialTheme.typography.labelSmall)
                    }
                }
            }
        }
    }
}

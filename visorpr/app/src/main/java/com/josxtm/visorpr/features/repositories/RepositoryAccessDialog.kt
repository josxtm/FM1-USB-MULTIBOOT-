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
import com.josxtm.visorpr.core.github.validClientId

@Composable
fun RepositoryAccessDialog(vm:RepositoryAccessViewModel,onClose:()->Unit) {
    val state by vm.state.collectAsState()
    val context=LocalContext.current
    var clientId by remember { mutableStateOf("") }
    var query by remember { mutableStateOf("") }
    var browserError by remember { mutableStateOf(false) }
    val close={vm.dismiss();onClose()}
    Dialog(onDismissRequest=close) {
        Surface(shape=MaterialTheme.shapes.large) {
            Column(Modifier.fillMaxWidth().padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Text("Repositorios GitHub",modifier=Modifier.weight(1f),style=MaterialTheme.typography.titleLarge)
                    TextButton(onClick=close){Text("Cerrar")}
                }
                Text("Directorio de solo lectura. Agenda y Relaciones siguen mostrando la muestra histórica hasta conectar sus datos.")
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
                if(state.message.isNotBlank()) Text(state.message,style=MaterialTheme.typography.bodySmall)
                if(state.connected) {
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
                        Text("Seleccionado: ${it.fullName} · lectura de PR pendiente de integración",color=MaterialTheme.colorScheme.primary)
                    }
                    Row {
                        TextButton(enabled=!state.loading,onClick=vm::refresh){Text("Actualizar")}
                        TextButton(onClick=vm::disconnect){Text("Cerrar sesión local")}
                    }
                    Text("Sesión temporal en memoria. Al reiniciar el proceso se pierde la conexión.",style=MaterialTheme.typography.labelSmall)
                }
            }
        }
    }
}

package com.josxtm.visorpr.features.feedback

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog

/** Owner configuration uses public IDs, never a secret or a manually pasted token. */
@Composable
fun FeedbackAuthorizationDialog(reader:FeedbackReaderIdentity,state:FeedbackAuthorizationState,
    onConnect:(FeedbackAuthorizationConfig)->Unit,onDisconnect:()->Unit,onClose:()->Unit) {
    val context=LocalContext.current
    var client by remember(reader) { mutableStateOf("") }
    var app by remember(reader) { mutableStateOf("") }
    var repository by remember(reader) { mutableStateOf("") }
    var installation by remember(reader) { mutableStateOf("") }
    var branch by remember(reader) { mutableStateOf("main") }
    var approved by remember(reader) { mutableStateOf(false) }
    var browserError by remember { mutableStateOf(false) }
    val config=parseFeedbackConfig(reader,client,app,repository,installation,branch,approved)
    val busy=state.phase in setOf(FeedbackAuthorizationPhase.REQUESTING,FeedbackAuthorizationPhase.WAITING,FeedbackAuthorizationPhase.VERIFYING)
    val verified=state.phase==FeedbackAuthorizationPhase.VERIFIED
    Dialog(onDismissRequest=onClose) {
        Surface(shape=MaterialTheme.shapes.large) {
            Column(Modifier.fillMaxWidth().heightIn(max=620.dp).verticalScroll(rememberScrollState()).padding(16.dp),
                verticalArrangement=Arrangement.spacedBy(8.dp)) {
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Text("Autorización de Feedback",Modifier.weight(1f),style=MaterialTheme.typography.titleLarge)
                    TextButton(onClick=onClose) { Text("Cerrar") }
                }
                Text("Destino exclusivo: ${FeedbackEndpointPolicy.REPOSITORY}. Esta pantalla solo verifica permisos mediante lectura; no envía notas.")
                Text("Cuenta lectora ID ${reader.accountId} · App A ID ${reader.appId}",style=MaterialTheme.typography.labelSmall)
                if(!verified) {
                    Text("Crea una GitHub App B distinta, con Device Flow y tokens expirables, Contents: Read and write y Metadata: Read-only. Instálala solo en el repositorio privado dedicado, inicializado con una rama.",style=MaterialTheme.typography.bodySmall)
                    Text("Introduce únicamente identificadores públicos. Nunca contraseñas, tokens ni Client Secret.",style=MaterialTheme.typography.labelMedium)
                    OutlinedTextField(client,{client=it;approved=false},label={Text("Client ID público de App B")},enabled=!busy,singleLine=true,modifier=Modifier.fillMaxWidth())
                    OutlinedTextField(app,{app=it;approved=false},label={Text("App B ID numérico")},enabled=!busy,singleLine=true,modifier=Modifier.fillMaxWidth())
                    OutlinedTextField(repository,{repository=it;approved=false},label={Text("ID del repositorio privado")},enabled=!busy,singleLine=true,modifier=Modifier.fillMaxWidth())
                    OutlinedTextField(installation,{installation=it;approved=false},label={Text("Installation ID de App B")},enabled=!busy,singleLine=true,modifier=Modifier.fillMaxWidth())
                    OutlinedTextField(branch,{branch=it;approved=false},label={Text("Rama del destino")},enabled=!busy,singleLine=true,modifier=Modifier.fillMaxWidth())
                    Row(verticalAlignment=Alignment.CenterVertically) {
                        Checkbox(checked=approved,onCheckedChange={approved=it},enabled=!busy)
                        Text("Confirmo que he restringido App B a este repositorio privado y mantendré su privacidad.",style=MaterialTheme.typography.bodySmall)
                    }
                    Button(enabled=!busy && config!=null,onClick={config?.let(onConnect)}) { Text("Autorizar App B") }
                }
                state.userCode?.let { code ->
                    Text("Código de autorización",style=MaterialTheme.typography.labelMedium)
                    Text(code,style=MaterialTheme.typography.headlineMedium)
                    Button(onClick={
                        browserError=runCatching { context.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse("https://github.com/login/device"))) }.isFailure
                    }) { Text("Abrir GitHub") }
                    if(browserError) Text("Abre github.com/login/device en un navegador.")
                }
                if(busy) LinearProgressIndicator(Modifier.fillMaxWidth())
                if(state.message.isNotBlank()) Text(state.message)
                state.destination?.let { destination ->
                    Text("Repositorio ID ${destination.repositoryId} · instalación ${destination.installationId} · rama ${destination.branch}",style=MaterialTheme.typography.labelSmall)
                }
                if(busy || verified) TextButton(onClick={onDisconnect();approved=false}) {
                    Text(if(verified) "Cerrar sesión local de Feedback" else "Cancelar autorización")
                }
                Text("Sesión temporal. Al caducar, cerrar la sesión lectora o reiniciar el proceso, se requiere autorización nueva.",style=MaterialTheme.typography.labelSmall)
            }
        }
    }
}

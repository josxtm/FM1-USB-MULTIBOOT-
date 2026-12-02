package com.josxtm.visorpr.features.feedback

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.core.FeedbackDraft
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import java.util.UUID
import org.json.JSONObject

private data class PreviewRequest(val keys:Set<String>,val context:Boolean,val id:UUID=UUID.randomUUID())
private data class PreviewState(val request:PreviewRequest?=null,val loading:Boolean=false,val bundle:FeedbackBundle?=null,
    val status:FeedbackSyncStatus?=null,val error:Boolean=false)

/** Local review and staging only. No remote transfer. */
@Composable
fun FeedbackTransferReview(draft:FeedbackDraft,attachments:List<LocalAttachment>,repositoryName:String,
    writerState:FeedbackAuthorizationState?=null,
    onPrepare:suspend (Set<String>,Boolean)->FeedbackBundle?,
    onStatus:suspend (String)->FeedbackSyncStatus?={null},
    onStage:suspend (Set<String>,Boolean,String)->FeedbackSyncStatus?={_,_,_->null},
    onDismiss:()->Unit) {
    var selected by remember(draft.id,draft.revision) { mutableStateOf(emptySet<String>()) }
    var includeContext by remember(draft.id,draft.revision) { mutableStateOf(false) }
    var request by remember(draft.id,draft.revision) { mutableStateOf<PreviewRequest?>(null) }
    val prepare by rememberUpdatedState(onPrepare)
    val readStatus by rememberUpdatedState(onStatus)
    val stage by rememberUpdatedState(onStage)
    val scope=rememberCoroutineScope()
    val verified=writerState?.phase==FeedbackAuthorizationPhase.VERIFIED && writerState.verificationId!=null
    var consent by remember(request,writerState?.verificationId) { mutableStateOf(false) }
    var staging by remember { mutableStateOf(false) }
    var stageResult by remember(request,writerState?.verificationId) { mutableStateOf<FeedbackSyncStatus?>(null) }
    var stageError by remember(request,writerState?.verificationId) { mutableStateOf(false) }
    val preview by produceState(PreviewState(),request,writerState?.verificationId) {
        value=PreviewState()
        val wanted=request ?: return@produceState
        value=PreviewState(request=wanted,loading=true)
        try {
            val bundle=prepare(wanted.keys,wanted.context)
            val state=if(bundle!=null && verified) readStatus(bundle.manifest.hash) else null
            value=PreviewState(wanted,bundle=bundle,status=state,error=bundle==null)
        } catch(cancel:CancellationException) { throw cancel }
        catch(_:Exception) { value=PreviewState(request=wanted,error=true) }
    }
    val exact=request!=null && preview.request==request && preview.bundle!=null && !preview.loading
    val presentation=presentFeedbackSync(if(exact) stageResult ?: preview.status else null,verified,exact,staging)
    val selectedBytes=attachments.filter { it.key in selected }.sumOf { it.bytes }
    val textSize=draft.text.toByteArray(Charsets.UTF_8).size
    val canPrepare=draft.text.isNotBlank() && textSize<=65536 &&
        selectedBytes<FeedbackEndpointPolicy.MAX_NOTE_BYTES
    AlertDialog(onDismissRequest={if(!staging) onDismiss()},
        title={ Text("Revisión local de Feedback") },
        text={
            Column(Modifier.fillMaxWidth().heightIn(max=480.dp).verticalScroll(rememberScrollState()),
                verticalArrangement=Arrangement.spacedBy(8.dp)) {
                Text("Destino previsto: ${FeedbackEndpointPolicy.REPOSITORY} " +
                    (if(verified) "(comprobado por lectura)" else "(sin verificar)") +
                    ". Guardar en cola es local; no se enviará ningún archivo.",style=MaterialTheme.typography.bodySmall)
                Text("Texto de la anotación · $textSize bytes",style=MaterialTheme.typography.labelLarge)
                Text(draft.text)
                Text("Adjuntos opcionales · ninguno seleccionado por defecto",style=MaterialTheme.typography.labelLarge)
                if(attachments.isEmpty()) Text("Sin adjuntos.")
                attachments.forEachIndexed { index,item ->
                    val allowed=item.bytes in 1L..FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES.toLong()
                    Row(verticalAlignment=Alignment.CenterVertically) {
                        Checkbox(checked=item.key in selected,enabled=allowed && !staging,onCheckedChange={ checked ->
                            selected=if(checked) selected+item.key else selected-item.key
                            request=null
                        })
                        Column(Modifier.weight(1f)) {
                            Text("Adjunto ${index+1} · ${item.mime} · ${item.bytes} bytes")
                            Text(item.key,style=MaterialTheme.typography.labelSmall)
                            if(!allowed) Text("Supera el límite remoto de 1 MiB.",color=MaterialTheme.colorScheme.error)
                        }
                    }
                }
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Checkbox(checked=includeContext,enabled=!staging,onCheckedChange={includeContext=it;request=null})
                    Text("Incluir repositorio y objeto de origen: $repositoryName")
                }
                if(includeContext) draft.context.selectedObject?.let { Text(it,style=MaterialTheme.typography.bodySmall) }
                Text("Adjuntos seleccionados: ${selected.size} · $selectedBytes bytes. Límite del paquete: 3 MiB.",style=MaterialTheme.typography.bodySmall)
                if(!canPrepare) Text("Reduce el tamaño del texto o de los adjuntos.",color=MaterialTheme.colorScheme.error)
                OutlinedButton(enabled=canPrepare && !preview.loading && !staging,onClick={request=PreviewRequest(selected.toSet(),includeContext)}) {
                    Text("Comprobar paquete")
                }
                if(request!=null) {
                    if(preview.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
                    if(preview.error) Text("No se pudo verificar el borrador, los archivos, el presupuesto o la revisión de compilación. No se ha preparado ningún envío.",color=MaterialTheme.colorScheme.error)
                    preview.bundle?.takeIf { exact }?.let { bundle ->
                        Text("Paquete comprobado · ${bundle.manifest.size+bundle.attachments.sumOf { it.size }} bytes",color=MaterialTheme.colorScheme.primary)
                        Text("SHA-256 del manifiesto: ${bundle.manifest.hash}",style=MaterialTheme.typography.labelSmall)
                        Text(JSONObject(bundle.manifest.bytes().toString(Charsets.UTF_8)).toString(2),
                            style=MaterialTheme.typography.bodySmall)
                    }
                }
                Text(presentation.title,style=MaterialTheme.typography.labelLarge)
                Text(presentation.detail,style=MaterialTheme.typography.bodySmall)
                if(presentation.canQueue || consent) Row(verticalAlignment=Alignment.CenterVertically) {
                    Checkbox(checked=consent,enabled=presentation.canQueue && !staging,
                        onCheckedChange={consent=it})
                    Text("Autorizo guardar este paquete exacto en la cola local.",style=MaterialTheme.typography.bodySmall)
                }
                if(staging) LinearProgressIndicator(Modifier.fillMaxWidth())
                if(stageError) Text("No se pudo guardar. Comprueba de nuevo el paquete y la autorización.",color=MaterialTheme.colorScheme.error)
            }
        },
        confirmButton={
            TextButton(enabled=presentation.canQueue && consent && !staging,onClick={
                val wanted=request ?: return@TextButton
                val bundle=preview.bundle ?: return@TextButton
                if(!exact || !consent || staging) return@TextButton
                staging=true
                consent=false
                stageError=false
                scope.launch {
                    try {
                        val result=stage(wanted.keys,wanted.context,bundle.manifest.hash)
                        stageResult=result
                        stageError=result!=FeedbackSyncStatus.Queued
                    } catch(cancel:CancellationException) { throw cancel }
                    catch(_:Exception) { stageError=true }
                    finally { staging=false }
                }
            }) { Text("Guardar en cola") }
        },
        dismissButton={ TextButton(onClick=onDismiss,enabled=!staging) { Text("Cerrar revisión") } })
}

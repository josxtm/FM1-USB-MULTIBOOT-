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
import org.json.JSONObject

private data class PreviewRequest(val keys:Set<String>,val context:Boolean)
private data class PreviewState(val loading:Boolean=false,val bundle:FeedbackBundle?=null,val error:Boolean=false)

/** Review only. No consent ticket is issued and no package is staged until
 * a verified, independent Feedback App destination is available. */
@Composable
fun FeedbackTransferReview(draft:FeedbackDraft,attachments:List<LocalAttachment>,repositoryName:String,
    writerState:FeedbackAuthorizationState?=null,
    onPrepare:suspend (Set<String>,Boolean)->FeedbackBundle?,onDismiss:()->Unit) {
    var selected by remember(draft.id,draft.revision) { mutableStateOf(emptySet<String>()) }
    var includeContext by remember(draft.id,draft.revision) { mutableStateOf(false) }
    var request by remember(draft.id,draft.revision) { mutableStateOf<PreviewRequest?>(null) }
    val prepare by rememberUpdatedState(onPrepare)
    val preview by produceState(PreviewState(),request) {
        value=PreviewState()
        val wanted=request ?: return@produceState
        value=PreviewState(loading=true)
        try {
            val bundle=prepare(wanted.keys,wanted.context)
            value=PreviewState(bundle=bundle,error=bundle==null)
        } catch(cancel:CancellationException) { throw cancel }
        catch(_:Exception) { value=PreviewState(error=true) }
    }
    val selectedBytes=attachments.filter { it.key in selected }.sumOf { it.bytes }
    val textSize=draft.text.toByteArray(Charsets.UTF_8).size
    val canPrepare=draft.text.isNotBlank() && textSize<=65536 &&
        selectedBytes<FeedbackEndpointPolicy.MAX_NOTE_BYTES
    AlertDialog(onDismissRequest=onDismiss,
        title={ Text("Revisión local de Feedback") },
        text={
            Column(Modifier.fillMaxWidth().heightIn(max=480.dp).verticalScroll(rememberScrollState()),
                verticalArrangement=Arrangement.spacedBy(8.dp)) {
                val verified=writerState?.phase==FeedbackAuthorizationPhase.VERIFIED
                Text("Destino previsto: ${FeedbackEndpointPolicy.REPOSITORY} " +
                    (if(verified) "(comprobado por lectura)" else "(sin verificar)") +
                    ". No se enviará ni se pondrá en cola ningún archivo.",style=MaterialTheme.typography.bodySmall)
                Text("Texto de la anotación · $textSize bytes",style=MaterialTheme.typography.labelLarge)
                Text(draft.text)
                Text("Adjuntos opcionales · ninguno seleccionado por defecto",style=MaterialTheme.typography.labelLarge)
                if(attachments.isEmpty()) Text("Sin adjuntos.")
                attachments.forEachIndexed { index,item ->
                    val allowed=item.bytes in 1L..FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES.toLong()
                    Row(verticalAlignment=Alignment.CenterVertically) {
                        Checkbox(checked=item.key in selected,enabled=allowed,onCheckedChange={ checked ->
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
                    Checkbox(checked=includeContext,onCheckedChange={includeContext=it;request=null})
                    Text("Incluir repositorio y objeto de origen: $repositoryName")
                }
                if(includeContext) draft.context.selectedObject?.let { Text(it,style=MaterialTheme.typography.bodySmall) }
                Text("Adjuntos seleccionados: ${selected.size} · $selectedBytes bytes. Límite del paquete: 3 MiB.",style=MaterialTheme.typography.bodySmall)
                if(!canPrepare) Text("Reduce el tamaño del texto o de los adjuntos.",color=MaterialTheme.colorScheme.error)
                OutlinedButton(enabled=canPrepare && !preview.loading,onClick={request=PreviewRequest(selected.toSet(),includeContext)}) {
                    Text("Comprobar paquete")
                }
                if(request!=null) {
                    if(preview.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
                    if(preview.error) Text("No se pudo verificar el borrador, los archivos, el presupuesto o la revisión de compilación. No se ha preparado ningún envío.",color=MaterialTheme.colorScheme.error)
                    preview.bundle?.let { bundle ->
                        Text("Paquete comprobado · ${bundle.manifest.size+bundle.attachments.sumOf { it.size }} bytes",color=MaterialTheme.colorScheme.primary)
                        Text("SHA-256 del manifiesto: ${bundle.manifest.hash}",style=MaterialTheme.typography.labelSmall)
                        Text(JSONObject(bundle.manifest.bytes().toString(Charsets.UTF_8)).toString(2),
                            style=MaterialTheme.typography.bodySmall)
                    }
                }
            }
        },
        confirmButton={ TextButton(onClick={},enabled=false) { Text("Enviar") } },
        dismissButton={ TextButton(onClick=onDismiss) { Text("Cerrar revisión") } })
}

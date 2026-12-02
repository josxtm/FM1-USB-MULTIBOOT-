package com.josxtm.visorpr.features.feedback

import android.content.ActivityNotFoundException
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import java.util.UUID

private const val issueForm = "https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/new"

@Composable
internal fun PublicIssueReview(noteId: UUID, onDismiss: () -> Unit) {
    val context = LocalContext.current
    val title = "[VisorPR] $noteId"
    var body by remember(noteId) { mutableStateOf("") }
    var consent by remember(noteId, body) { mutableStateOf(false) }
    var message by remember(noteId, body) { mutableStateOf("") }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Revisar incidencia pública") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                Text("Cualquier persona podrá leer la incidencia en josxtm/FM1-USB-MULTIBOOT-. Escribe solo lo que quieras hacer público.")
                Text(title)
                OutlinedTextField(value = body, onValueChange = { body = it },
                    label = { Text("Texto para GitHub") })
                Text("Si ya abriste una incidencia para esta nota, busca su identificador antes de crear otra.")
                TextButton(enabled = body.isNotBlank(), onClick = { consent = !consent }) {
                    Text(if (consent) "✓ Texto revisado para publicación" else "Confirmar que he revisado el texto")
                }
                if (consent) {
                    val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                    TextButton(onClick = {
                        clipboard.setPrimaryClip(ClipData.newPlainText("Título", title))
                        message = "Título copiado."
                    }) { Text("Copiar título") }
                    TextButton(onClick = {
                        clipboard.setPrimaryClip(ClipData.newPlainText("Texto", body))
                        message = "Texto copiado."
                    }) { Text("Copiar texto revisado") }
                }
                if (message.isNotBlank()) Text(message)
            }
        },
        confirmButton = {
            TextButton(enabled = consent && body.isNotBlank(), onClick = {
                try {
                    context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(issueForm)))
                    message = "Pega el título y el texto y confirma en GitHub. Recepción pendiente de verificar."
                } catch (_: ActivityNotFoundException) {
                    message = "Abre el formulario en un navegador: $issueForm"
                }
            }) { Text("Abrir GitHub") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cerrar") } }
    )
}

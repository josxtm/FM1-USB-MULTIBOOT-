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
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.util.UUID

private const val issueForm = PublicIssueReceipt.ISSUES + "new"

@Composable
internal fun PublicIssueReview(noteId: UUID, onDismiss: () -> Unit) {
    val context = LocalContext.current
    val title = "[VisorPR] $noteId"
    var body by remember(noteId) { mutableStateOf("") }
    var consent by remember(noteId, body) { mutableStateOf(false) }
    var message by remember(noteId, body) { mutableStateOf("") }
    val receipts = remember(context) { context.getSharedPreferences("verified_public_issues", Context.MODE_PRIVATE) }
    var receipt by remember(noteId) { mutableStateOf(receipts.getString(noteId.toString(), null)) }
    var reference by remember(noteId) { mutableStateOf("") }
    var checking by remember(noteId) { mutableStateOf(false) }
    var result by remember(noteId) { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Revisar incidencia pública") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                val saved = receipt
                if (saved != null) {
                    Text("Recepción verificada en GitHub")
                    Text(PublicIssueReceipt.ISSUES + saved.substringBefore(':'))
                    Text("ID de incidencia " + saved.substringAfter(':'))
                } else {
                    OutlinedTextField(value = reference, enabled = !checking, singleLine = true,
                        onValueChange = { reference = it; result = "" },
                        label = { Text("Número o enlace de una incidencia existente") })
                    TextButton(enabled = reference.isNotBlank() && !checking, onClick = {
                        val number = runCatching { PublicIssueReceipt.number(reference) }.getOrNull()
                        if (number == null) {
                            result = "Introduce un número o el enlace de Issues del repositorio FM1."
                        } else {
                            checking = true
                            scope.launch {
                                try {
                                    val id = withContext(Dispatchers.IO) { PublicIssueReceipt.fetch(noteId, number) }
                                    val record = "$number:$id"
                                    receipts.edit().putString(noteId.toString(), record).apply()
                                    receipt = record
                                    message = ""
                                } catch (cancelled: CancellationException) {
                                    throw cancelled
                                } catch (_: IllegalArgumentException) {
                                    result = "La incidencia no corresponde a esta nota."
                                } catch (_: Exception) {
                                    result = "No se pudo verificar en GitHub. Comprueba el número y vuelve a intentarlo."
                                } finally {
                                    checking = false
                                }
                            }
                        }
                    }) { Text(if (checking) "Verificando…" else "Verificar recepción") }
                    if (result.isNotBlank()) Text(result)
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
                }
                if (message.isNotBlank()) Text(message)
            }
        },
        confirmButton = {
            TextButton(enabled = receipt == null && !checking && consent && body.isNotBlank(), onClick = {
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

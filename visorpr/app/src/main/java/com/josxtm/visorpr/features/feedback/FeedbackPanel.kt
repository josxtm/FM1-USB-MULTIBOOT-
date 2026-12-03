package com.josxtm.visorpr.features.feedback

import android.Manifest
import android.graphics.Bitmap
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.rememberGraphicsLayer
import androidx.compose.ui.graphics.layer.drawLayer
import androidx.compose.ui.layout.ContentScale
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull
import java.util.UUID
import com.josxtm.visorpr.core.FeedbackDraft
import com.josxtm.visorpr.core.FeedbackContext
import com.josxtm.visorpr.core.FeedbackScreen
import com.josxtm.visorpr.core.NormalizedPosition
import com.josxtm.visorpr.core.normalizePosition
import com.josxtm.visorpr.core.restorePosition
import android.content.pm.PackageManager
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.testTagsAsResourceId
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.core.Point
import com.josxtm.visorpr.core.clampPosition
import kotlin.math.roundToInt

// Debug-only lifecycle evidence. Never record the note, bitmap, IDs or exception message.
private fun captureTrace(stage: String) {
    if (com.josxtm.visorpr.BuildConfig.DEBUG) android.util.Log.d("VisorPRCapture", stage)
}

// Reusable internal overlay. No Dialog or system overlay; only the panel consumes touches.
// The parent supplies an IME-safe viewport.
@Composable
fun FeedbackOverlay(
    state: FeedbackEditorState,
    onEdit: (String) -> Unit,
    onRetry: () -> Unit,
    onFlush: () -> Unit,
    speech: LocalSpeech,
    attachments: List<LocalAttachment>,
    attachmentBusy: Boolean,
    attachmentMessage: String,
    onAttach: (Uri) -> Unit,
    onRemoveAttachment: (String) -> Unit,
    onCapture: (Bitmap) -> Unit,
    onPreview: suspend (UUID,String) -> Bitmap?,
    history: List<FeedbackDraft>,
    historyMessage: String,
    onHistory: () -> Unit,
    onOpenDraft: (UUID) -> Unit,
    onNewDraft: () -> Unit,
    currentContext: FeedbackContext,
    activate: (FeedbackContext) -> Unit,
    modifier: Modifier = Modifier,
    allowMedia: Boolean = true,
    allowDictation: Boolean = allowMedia,
    content: @Composable (openFeedback: () -> Unit) -> Unit
) {
    var visible by rememberSaveable { mutableStateOf(false) }
    var minimized by rememberSaveable { mutableStateOf(false) }
    var expanded by rememberSaveable { mutableStateOf(false) }
    val ctx = LocalContext.current
    LaunchedEffect(visible) { if (visible) activate(currentContext) }
    val screenKey = currentContext.screen.name
    val prefs = remember(ctx) { ctx.getSharedPreferences("feedback_panel_lab",0) }
    var nx by remember(screenKey) { mutableStateOf(prefs.getFloat("x-$screenKey", prefs.getFloat("x",0f)).takeIf { it.isFinite() }?.coerceIn(0f,1f) ?: 0f) }
    var ny by remember(screenKey) { mutableStateOf(prefs.getFloat("y-$screenKey", prefs.getFloat("y",0f)).takeIf { it.isFinite() }?.coerceIn(0f,1f) ?: 0f) }
    var panelSize by remember { mutableStateOf(IntSize.Zero) }
    var backgroundSize by remember { mutableStateOf(IntSize.Zero) }
    var historyOpen by rememberSaveable { mutableStateOf(false) }
    var captureBusy by remember { mutableStateOf(false) }
    var captureMessage by remember { mutableStateOf("") }
    val backgroundLayer = rememberGraphicsLayer()
    var pendingCapture by remember { mutableStateOf<CaptureFrameGate?>(null) }
    val scope = rememberCoroutineScope()
    val draftId = state.draft?.id
    // Do not save an open consent/review across rotation, note edits or origin changes.
    var reviewOpen by remember(draftId,state.draft?.revision,attachments,currentContext,visible,minimized) {
        mutableStateOf(false)
    }
    var editor by remember(draftId) { mutableStateOf(TextFieldValue(state.draft?.text.orEmpty(),TextRange(state.draft?.text?.length ?: 0))) }
    // Seed on draft change only. Typing and dictation update editor synchronously.
    // Reapplying earlier text from a composition can discard newer IME characters.
    val gate = remember { FeedbackOperationGate() }
    val editorInstance = remember { UUID.randomUUID() }
    // Bind every operation to this mounted editor, the note and the visible view.
    // ActivityResult launch slots deliberately survive origin changes until the result
    // returns; a second launch must never replace a still outstanding ticket.
    var permissionTicket by remember { mutableStateOf<FeedbackOperationGate.Ticket?>(null) }
    var attachmentTicket by remember { mutableStateOf<FeedbackOperationGate.Ticket?>(null) }
    var dictationTicket by remember { mutableStateOf<FeedbackOperationGate.Ticket?>(null) }
    val origin = draftId?.takeIf { visible && !minimized && (allowMedia || allowDictation) }?.let {
        FeedbackOperationGate.Origin(editorInstance,it,currentContext.toString())
    }
    DisposableEffect(origin) {
        gate.update(origin)
        onDispose {
            pendingCapture?.cancel()
            gate.invalidate()
            speech.cancel()
        }
    }
    val cancelVoice: () -> Unit = {
        dictationTicket?.let(gate::cancel)
        dictationTicket = null
        speech.cancel()
    }
    LaunchedEffect(speech.listening,speech.finishing) {
        if (!speech.listening && !speech.finishing) {
            dictationTicket?.let(gate::cancel)
            dictationTicket = null
        }
    }
    val onFinal by rememberUpdatedState<(FeedbackOperationGate.Ticket,String) -> Unit> { ticket,spoken ->
        if (gate.finish(ticket) && allowDictation && visible && !minimized && draftId == ticket.origin.draft) {
            val result = insertDictation(editor.text,editor.selection.start,editor.selection.end,spoken)
            editor = TextFieldValue(result.text,TextRange(result.cursor))
            onEdit(result.text)
        }
        if (dictationTicket == ticket) dictationTicket = null
    }
    val startVoice: () -> Unit = {
        if (allowDictation && !speech.listening && !speech.finishing) {
            gate.begin(FeedbackOperationGate.Kind.DICTATION)?.let { ticket ->
                dictationTicket = ticket
                speech.start { onFinal(ticket,it) }
                if (!speech.listening && !speech.finishing) {
                    gate.cancel(ticket)
                    dictationTicket = null
                }
            }
        }
    }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val ticket = permissionTicket
        permissionTicket = null
        if (ticket != null && gate.finish(ticket) && allowDictation) {
            if (granted) startVoice() else speech.permissionDenied()
        }
    }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val ticket = attachmentTicket
        attachmentTicket = null
        if (ticket != null && gate.finish(ticket) && allowMedia && uri != null && draftId == ticket.origin.draft) onAttach(uri)
    }
    val currentCapture by rememberUpdatedState(onCapture)

    val reviewDraft=state.draft
    if(reviewOpen && visible && !minimized && reviewDraft!=null &&
        state.saveState == DraftSaveState.SAVED_LOCAL && !attachmentBusy && !captureBusy) {
        PublicIssueReview(reviewDraft.id, onDismiss = { reviewOpen = false })
    }
    BoxWithConstraints(modifier.fillMaxSize()) {
        val density = LocalDensity.current
        val vw = with(density) { maxWidth.toPx() }
        val vh = with(density) { maxHeight.toPx() }
        val currentSize by rememberUpdatedState(panelSize)
        val position = restorePosition(NormalizedPosition(nx,ny),vw,vh,panelSize.width.toFloat(),panelSize.height.toFloat())
        // The floating editor is a sibling of the recorded viewer content.
        Box(Modifier.fillMaxSize().onSizeChanged {
            if (backgroundSize != it) pendingCapture?.cancel()
            backgroundSize = it
        }.drawWithContent {
            // Reading pendingCapture here invalidates this draw on a new request.
            // No layer recording during ordinary rendering, even with Feedback open.
            val request = pendingCapture
            if (allowMedia && visible && !minimized && request != null &&
                request.claimRecording(size.width.roundToInt(), size.height.roundToInt())) {
                try {
                    backgroundLayer.record { this@drawWithContent.drawContent() }
                    drawLayer(backgroundLayer)
                    captureTrace("frame-recorded")
                    request.finishRecording()
                } catch (failure: Exception) {
                    request.failRecording(failure)
                    drawContent()
                }
            } else drawContent()
        }.background(MaterialTheme.colorScheme.background)) {
            content { visible = true; minimized = false }
        }
        if (visible) {
            val width = if (minimized) minOf(maxWidth, 200.dp)
                else if (expanded) minOf(maxWidth, 720.dp) else minOf(maxWidth * .94f, 460.dp)
            val compactHeight = maxHeight < 300.dp
            val limit = if (expanded || compactHeight) maxHeight else maxHeight * .88f
            Surface(
                modifier = Modifier
                    .offset { IntOffset(position.x.roundToInt(),position.y.roundToInt()) }
                    .width(width)
                    .heightIn(max = limit)
                    .onSizeChanged { panelSize = it }
                    .semantics { testTagsAsResourceId = true }.testTag("visorpr_feedback_panel"),
                shape = MaterialTheme.shapes.large,
                color = Color(0xF2222D39),
                contentColor = Color(0xFFF0F4F7),
                shadowElevation = 6.dp
            ) {
                Column(Modifier.padding(8.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(if (minimized) "Feedback" else "Feedback · mover",
                            modifier = Modifier.weight(1f)
                                .heightIn(min = 40.dp)
                                .semantics { contentDescription = "Arrastrar ventana de Feedback" }
                                .pointerInput(vw,vh,screenKey) {
                                    detectDragGestures(
                                        onDragEnd = { prefs.edit().putFloat("x-$screenKey",nx).putFloat("y-$screenKey",ny).apply() },
                                        onDragCancel = { prefs.edit().putFloat("x-$screenKey",nx).putFloat("y-$screenKey",ny).apply() }
                                    ) { change, amount ->
                                        change.consume()
                                        val w = currentSize.width.toFloat()
                                        val h = currentSize.height.toFloat()
                                        val previous = restorePosition(NormalizedPosition(nx,ny),vw,vh,w,h)
                                        val next = normalizePosition(Point(previous.x+amount.x,previous.y+amount.y),vw,vh,w,h)
                                        nx = next.x; ny = next.y
                                    }
                                },
                            style = MaterialTheme.typography.titleSmall)
                        TextButton(onClick = { gate.invalidate(); cancelVoice(); onFlush(); minimized = !minimized }) { Text(if (minimized) "Abrir" else "−", color = Color.White) }
                        if (!minimized) {
                            TextButton(onClick = { expanded = !expanded }) { Text(if (expanded) "↙" else "↗", color = Color.White, modifier = Modifier.semantics { contentDescription = if (expanded) "Contraer" else "Expandir" }) }
                            TextButton(onClick = { gate.invalidate(); cancelVoice(); onFlush(); visible = false }) { Text("×", color = Color.White, modifier = Modifier.semantics { contentDescription = "Cerrar Feedback" }) }
                        }
                    }
                    if (!minimized) {
                        Column(Modifier.weight(1f, fill = false).verticalScroll(rememberScrollState())) {
                            Text("Prueba local · no sincronizado", style = MaterialTheme.typography.labelMedium, color = Color(0xFFB6C5D3))
                            val draft = state.draft
                            if (draft != null) {
                                val origin = when (draft.context.screen) {
                                    FeedbackScreen.AGENDA -> "Agenda"
                                    FeedbackScreen.RELATIONS -> "Relaciones"
                                    FeedbackScreen.SETTINGS -> "Laboratorio"
                                }
                                Text(listOfNotNull(origin, draft.context.selectedObject).joinToString(" · "),
                                    style = MaterialTheme.typography.labelMedium)
                                if (draft.context != currentContext) Text(
                                    if (allowMedia) "Para añadir una captura, vuelve al origen de esta nota. Nueva nota toma la vista actual."
                                    else "La nota conserva su origen. Nueva nota toma la vista actual.",
                                    style = MaterialTheme.typography.labelSmall)
                                OutlinedTextField(
                                    value = editor, onValueChange = { value -> editor = value; onEdit(value.text) },
                                    modifier = Modifier.fillMaxWidth().padding(vertical = 6.dp),
                                    placeholder = { Text("Escribe tu anotación…") },
                                    minLines = if (compactHeight) 1 else 3,
                                    maxLines = if (compactHeight) 3 else if (expanded) 14 else 8,
                                    colors = OutlinedTextFieldDefaults.colors(
                                        focusedTextColor = Color.White, unfocusedTextColor = Color.White,
                                        cursorColor = Color(0xFF62DFB5),
                                        focusedBorderColor = Color(0xFF62DFB5),
                                        unfocusedBorderColor = Color(0xFF8290A0),
                                        focusedPlaceholderColor = Color(0xFFB6C5D3),
                                        unfocusedPlaceholderColor = Color(0xFFB6C5D3))
                                )
                            }
                            Text(when(state.saveState) {
                                DraftSaveState.LOADING -> "Cargando borrador…"
                                DraftSaveState.SAVING -> "Guardando en dispositivo…"
                                DraftSaveState.SAVED_LOCAL -> "Guardado local"
                                DraftSaveState.ERROR -> "No se pudo guardar o recuperar el borrador"
                            }, style = MaterialTheme.typography.labelMedium,
                                color = if (state.saveState == DraftSaveState.ERROR) Color(0xFFFFB4AB) else Color(0xFFB6C5D3))
                            if (state.saveState == DraftSaveState.ERROR) {
                                TextButton(onClick = onRetry) { Text("Reintentar", color = Color.White) }
                            }
                            val switchingAllowed = canSwitchDraft(state.saveState,attachmentBusy || captureBusy)
                            if (allowMedia || allowDictation) Row(verticalAlignment = Alignment.CenterVertically) {
                                if (allowMedia) TextButton(enabled = draft?.context == currentContext && !attachmentBusy && !captureBusy && captureSizeAllowed(backgroundSize.width,backgroundSize.height), onClick = {
                                    val ticket = gate.begin(FeedbackOperationGate.Kind.CAPTURE)
                                    if (ticket != null) {
                                        captureTrace("request-accepted")
                                        cancelVoice()
                                        captureBusy = true
                                        captureMessage = ""
                                        val request = CaptureFrameGate(backgroundSize.width, backgroundSize.height)
                                        pendingCapture = request
                                        scope.launch {
                                            try {
                                                val bitmap = withTimeoutOrNull(4_000L) {
                                                    request.awaitRecording()
                                                    // Read after the recording draw has returned.
                                                    withFrameNanos { }
                                                    check(request.validFor(backgroundSize.width, backgroundSize.height))
                                                    captureTrace("readback-start")
                                                    backgroundLayer.toImageBitmap().asAndroidBitmap()
                                                } ?: error("Capture frame/readback timed out")
                                                captureTrace("bitmap-ready")
                                                if (request.validFor(backgroundSize.width, backgroundSize.height) &&
                                                    bitmap.width == request.width && bitmap.height == request.height &&
                                                    gate.finish(ticket)) {
                                                    currentCapture(bitmap)
                                                    captureTrace("delivered")
                                                } else {
                                                    bitmap.recycle()
                                                    captureTrace("discarded-origin-or-size")
                                                }
                                            } catch (cancel: CancellationException) {
                                                captureTrace("cancelled")
                                                throw cancel
                                            } catch (failure: Exception) {
                                                captureTrace("failed:" + failure.javaClass.name)
                                                captureMessage = "No se pudo capturar el fondo de la app."
                                            } finally {
                                                request.cancel()
                                                if (pendingCapture === request) pendingCapture = null
                                                gate.cancel(ticket); captureBusy = false
                                                captureTrace("finished")
                                            }
                                        }
                                    } else captureTrace("request-rejected")
                                }) { Text("📷 Captura", color = Color(0xFF62DFB5)) }
                                if (allowDictation) TextButton(enabled = draft != null && !speech.finishing && permissionTicket == null, onClick = {
                                    if (speech.listening) speech.stop()
                                    else if (ctx.checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) startVoice()
                                    else gate.begin(FeedbackOperationGate.Kind.PERMISSION)?.let { ticket ->
                                        permissionTicket = ticket
                                        try { permission.launch(Manifest.permission.RECORD_AUDIO) }
                                        catch (_: Exception) { gate.cancel(ticket); permissionTicket = null; speech.permissionDenied() }
                                    }
                                }) { Text(if (speech.listening) "■ Detener" else "🎙 Voz", color = Color(0xFF62DFB5)) }
                                if (allowMedia) TextButton(enabled = draft != null && !attachmentBusy && !captureBusy && attachmentTicket == null, onClick = {
                                    gate.begin(FeedbackOperationGate.Kind.ATTACH)?.let { ticket ->
                                        cancelVoice()
                                        attachmentTicket = ticket
                                        try { picker.launch(AttachmentPolicy.mimeTypes) }
                                        catch (_: Exception) { gate.cancel(ticket); attachmentTicket = null; captureMessage = "No se pudo abrir el selector de archivos." }
                                    }
                                }) { Text("📎 Adjuntar", color = Color(0xFF62DFB5)) }
                            }
                            if (!allowMedia) Text(if (allowDictation) "Texto y dictado local. Cámara y adjuntos pendientes de validación." else "Solo texto por ahora.",style=MaterialTheme.typography.labelSmall)
                            if (allowDictation && (speech.listening || speech.finishing)) Text(if (speech.listening) "Escuchando…" else "Transcribiendo…", color = Color(0xFF62DFB5))
                            if (allowDictation && speech.partial.isNotBlank()) Text(speech.partial, color = Color(0xFFB6C5D3))
                            if (allowDictation && speech.message.isNotBlank()) Text(speech.message, style = MaterialTheme.typography.labelMedium)
                            if (captureBusy || attachmentBusy) Text("Procesando archivo…")
                            if (captureMessage.isNotBlank()) Text(captureMessage,color=Color(0xFFFFB4AB))
                            if (attachmentMessage.isNotBlank()) Text(attachmentMessage, color = Color(0xFFFFB4AB))
                            attachments.forEachIndexed { index, item ->
                                key(item.key,draftId) {
                                    val bitmap by produceState<Bitmap?>(null,item.key,draftId) {
                                        value = if (draftId != null && item.mime.startsWith("image/")) onPreview(draftId,item.key) else null
                                    }
                                    Row(verticalAlignment = Alignment.CenterVertically) {
                                        bitmap?.let { Image(it.asImageBitmap(),"Vista previa de imagen",Modifier.size(52.dp).padding(2.dp),contentScale=ContentScale.Fit) }
                                        Text("Adjunto ${index+1} · ${item.mime} · ${item.bytes / 1024} KiB", modifier = Modifier.weight(1f), style = MaterialTheme.typography.labelSmall)
                                        TextButton(enabled = !attachmentBusy && !captureBusy, onClick = { onRemoveAttachment(item.key) }) { Text("Quitar", color = Color.White) }
                                    }
                                }
                            }
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                TextButton(enabled = switchingAllowed,onClick = { cancelVoice(); onNewDraft() }) { Text("Nueva nota",color=Color(0xFF62DFB5)) }
                                TextButton(enabled = switchingAllowed,onClick = {
                                    cancelVoice(); historyOpen = !historyOpen
                                    if(historyOpen) onHistory()
                                }) { Text(if(historyOpen) "Ocultar historial" else "Historial",color=Color(0xFF62DFB5)) }
                            }
                            if(historyOpen) {
                                Text("Anotaciones guardadas en este dispositivo",style=MaterialTheme.typography.labelMedium)
                                if(history.isEmpty()) Text("Sin anotaciones.")
                                history.take(100).forEach { old ->
                                    TextButton(enabled = switchingAllowed && old.id != draftId,onClick = {
                                        cancelVoice(); onOpenDraft(old.id); historyOpen = false
                                    }) { Text((old.text.lineSequence().firstOrNull().orEmpty().take(80).ifBlank { "Sin texto" }) +
                                        if(old.id == draftId) " · actual" else "",color=Color.White) }
                                }
                            }
                            TextButton(enabled = switchingAllowed && draft?.canQueue == true &&
                                editor.text == draft.text && !speech.listening && !speech.finishing &&
                                permissionTicket == null && attachmentTicket == null,
                                onClick = { cancelVoice(); onFlush(); reviewOpen = true }) {
                                Text("Preparar incidencia pública", color = Color(0xFF62DFB5))
                            }
                            if(historyMessage.isNotBlank()) Text(historyMessage,color=Color(0xFFFFB4AB))
                            Text(if (allowDictation) "Solo en este dispositivo · Dictado local" else "Texto guardado solo en este dispositivo", style = MaterialTheme.typography.labelSmall,
                                color = Color(0xFFB6C5D3))
                        }
                    }
                }
            }
        }
    }
}

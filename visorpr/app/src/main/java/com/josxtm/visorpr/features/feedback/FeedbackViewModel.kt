package com.josxtm.visorpr.features.feedback

import android.app.Application
import com.josxtm.visorpr.BuildConfig
import android.net.Uri
import android.graphics.Bitmap
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.core.FeedbackContext
import com.josxtm.visorpr.core.FeedbackDraft
import android.content.Context
import com.josxtm.visorpr.core.data.FeedbackDraftRow
import com.josxtm.visorpr.core.data.LocalDatabase
import java.time.Instant
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

// Notes for the offline viewer share its original local workspace, including older lab notes.
// No credentials, uploads or network calls.
class FeedbackViewModel(application: Application) : AndroidViewModel(application) {
    private val dao = LocalDatabase.get(application).feedback()
    private var initialContext: FeedbackContext? = null
    private val prefs = application.getSharedPreferences("local_feedback", Context.MODE_PRIVATE)

    fun activate(context: FeedbackContext) {
        if (initialContext != null) return
        initialContext = context
        load(context)
    }
    private val _state = MutableStateFlow(FeedbackEditorState())
    val state = _state.asStateFlow()
    private val writes = Channel<FeedbackDraft>(Channel.CONFLATED)
    private val attachmentStore = LocalAttachments(application)
    private val _attachments = MutableStateFlow<List<LocalAttachment>>(emptyList())
    val attachments = _attachments.asStateFlow()
    private val _attachmentBusy = MutableStateFlow(false)
    val attachmentBusy = _attachmentBusy.asStateFlow()
    private val _attachmentMessage = MutableStateFlow("")
    val attachmentMessage = _attachmentMessage.asStateFlow()

    private val _history = MutableStateFlow<List<FeedbackDraft>>(emptyList())
    val history = _history.asStateFlow()
    private val _historyMessage = MutableStateFlow("")
    val historyMessage = _historyMessage.asStateFlow()

    fun refreshHistory() {
        val context = initialContext ?: return
        viewModelScope.launch {
            try {
                _history.value = dao.list(context.accountId,context.repositoryId).map { it.toDomain() }.sortedByDescending { it.updatedAt }
                _historyMessage.value = ""
            } catch (cancel: CancellationException) { throw cancel }
            catch (_: Exception) { _historyMessage.value = "No se pudo leer el historial local." }
        }
    }

    fun openDraft(id: java.util.UUID) = switchDraft {
        val row = dao.read(id.toString()) ?: error("Draft missing")
        row.toDomain().also { require(it.context.accountId == initialContext?.accountId &&
            it.context.repositoryId == initialContext?.repositoryId) }
    }
    fun newDraft(context: FeedbackContext) = switchDraft {
        FeedbackDraft.create(context,BuildConfig.VERSION_NAME).also { check(dao.save(FeedbackDraftRow.from(it))) }
    }
    private fun switchDraft(getDraft: suspend () -> FeedbackDraft) {
        val previous = _state.value
        if (!canSwitchDraft(previous.saveState, _attachmentBusy.value)) return
        _state.value = FeedbackEditorState()
        _historyMessage.value = ""
        viewModelScope.launch {
            try {
                val draft = getDraft()
                val items = withContext(Dispatchers.IO) { attachmentStore.list(draft.id) }
                _attachments.value = items
                prefs.edit().putString("lastDraft", draft.id.toString()).apply()
                _state.value = FeedbackEditorState(draft,DraftSaveState.SAVED_LOCAL)
                refreshHistory()
            } catch (cancel: CancellationException) { throw cancel }
            catch (_: Exception) {
                _state.value = previous
                _historyMessage.value = "No se pudo abrir la anotación. Se conserva la anterior."
            }
        }
    }
    suspend fun preview(id: java.util.UUID,key: String): Bitmap? {
        val context = initialContext ?: return null
        val draft = _state.value.draft ?: return null
        if (draft.id != id || draft.context.accountId != context.accountId ||
            draft.context.repositoryId != context.repositoryId) return null
        val bitmap = withContext(Dispatchers.IO) {
            try { attachmentStore.preview(id,key) }
            catch (cancel: CancellationException) { throw cancel }
            catch (_: Exception) { null }
        }
        return bitmap.takeIf { _state.value.draft?.id == id }
    }

    fun addCapture(bitmap: Bitmap) = changeAttachments { id ->
        require(captureSizeAllowed(bitmap.width,bitmap.height))
        val buffer = java.io.ByteArrayOutputStream()
        check(bitmap.compress(Bitmap.CompressFormat.PNG,100,buffer))
        attachmentStore.addBytes(id,"image/png",buffer.toByteArray())
    }
    fun addAttachment(uri: Uri) = changeAttachments { id -> attachmentStore.add(id,uri) }
    fun removeAttachment(key: String) = changeAttachments { id -> attachmentStore.remove(id,key) }
    private fun changeAttachments(action: (java.util.UUID) -> List<LocalAttachment>) {
        val id = _state.value.draft?.id ?: return
        if (_attachmentBusy.value) return
        _attachmentBusy.value = true
        _attachmentMessage.value = ""
        viewModelScope.launch {
            try {
                val result = withContext(Dispatchers.IO) { action(id) }
                if (_state.value.draft?.id == id) _attachments.value = result
            } catch (cancel: CancellationException) { throw cancel }
            catch (_: Exception) { _attachmentMessage.value = "Archivo no admitido, inaccesible o límite superado (5 archivos / 10 MiB cada uno / 20 MiB total)." }
            finally { _attachmentBusy.value = false }
        }
    }

    init {
        viewModelScope.launch {
            for (draft in writes) {
                val ok = try { dao.save(FeedbackDraftRow.from(draft)) }
                catch (cancel: CancellationException) { throw cancel }
                catch (_: Exception) { false }
                _state.value = _state.value.saved(draft.id, draft.revision, ok)
            }
        }
    }

    private fun load(context: FeedbackContext) {
        _state.value = FeedbackEditorState()
        viewModelScope.launch {
            try {
                val previous = prefs.getString("lastDraft", null)?.let { dao.read(it)?.toDomain() }
                val draft = previous?.takeIf { it.context.accountId == context.accountId && it.context.repositoryId == context.repositoryId }
                    ?: dao.list(context.accountId, context.repositoryId).firstOrNull()?.toDomain()
                    ?: FeedbackDraft.create(context, BuildConfig.VERSION_NAME)
                _attachments.value = withContext(Dispatchers.IO) { attachmentStore.list(draft.id) }
                _state.value = FeedbackEditorState(draft, DraftSaveState.SAVING)
                writes.send(draft)
            } catch (cancel: CancellationException) { throw cancel }
            catch (_: Exception) { _state.value = FeedbackEditorState(saveState = DraftSaveState.ERROR) }
        }
    }

    fun edit(text: String) {
        val next = _state.value.edit(text, Instant.now())
        if (next == _state.value) return
        _state.value = next
        next.draft?.let { writes.trySend(it) }
    }
    fun retry() {
        val current = _state.value
        val draft = current.draft
        if (draft == null) {
            if (current.saveState == DraftSaveState.ERROR) initialContext?.let(::load)
            return
        }
        _state.value = current.copy(saveState = DraftSaveState.SAVING)
        writes.trySend(draft)
    }
    fun flush() {
        val current = _state.value
        if (current.saveState == DraftSaveState.SAVING) current.draft?.let { writes.trySend(it) }
    }
}

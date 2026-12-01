package com.josxtm.visorpr.features.feedback

import android.app.Application
import android.net.Uri
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.core.FeedbackContext
import com.josxtm.visorpr.core.FeedbackDraft
import com.josxtm.visorpr.core.FeedbackScreen
import com.josxtm.visorpr.core.data.FeedbackDraftRow
import com.josxtm.visorpr.core.data.LocalDatabase
import java.time.Instant
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

// Isolated development lab; real repository context is supplied in the future host.
// No credentials, uploads or network calls.
class FeedbackViewModel(application: Application) : AndroidViewModel(application) {
    private val dao = LocalDatabase.get(application).feedback()
    private val context = FeedbackContext("local-lab", "visorpr-lab", FeedbackScreen.SETTINGS)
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
        load()
    }

    private fun load() {
        _state.value = FeedbackEditorState()
        viewModelScope.launch {
            try {
                val draft = dao.list(context.accountId, context.repositoryId).firstOrNull()?.toDomain()
                    ?: FeedbackDraft.create(context, "0.1.0-dev")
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
            if (current.saveState == DraftSaveState.ERROR) load()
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

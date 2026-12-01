package com.josxtm.visorpr.features.feedback

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.BuildConfig
import com.josxtm.visorpr.core.*
import com.josxtm.visorpr.core.data.LocalDatabase
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import java.time.Instant
import java.util.UUID
import kotlinx.coroutines.*
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock

data class EditorLease(val workspace:RepositoryWorkspace,val instance:UUID)
data class ScopedTextState(val lease:EditorLease?=null,val editor:FeedbackEditorState=FeedbackEditorState(),
    val history:List<FeedbackDraft> = emptyList(),val message:String="")

// Main-thread ViewModel operations; database work serialized by mutex. Keep
// unsaved revisions by UUID, not a single conflated global draft.
class DraftWriteBuffer {
    private val drafts=linkedMapOf<UUID,FeedbackDraft>()
    fun offer(draft:FeedbackDraft) {
        val old=drafts[draft.id]
        require(old==null || old.context==draft.context)
        if(old==null || draft.revision>=old.revision) drafts[draft.id]=draft
    }
    fun take():FeedbackDraft? = drafts.entries.firstOrNull()?.let { entry ->
        drafts.remove(entry.key)
    }
}
class ScopedTextFeedbackViewModel(application:Application):AndroidViewModel(application) {
    private val dao=LocalDatabase.get(application).feedback()
    private val _state=MutableStateFlow(ScopedTextState())
    val state=_state.asStateFlow()
    private val pending=DraftWriteBuffer()
    private val failed=linkedMapOf<UUID,FeedbackDraft>()
    private val wake=Channel<Unit>(Channel.CONFLATED)
    private val lock=Mutex()
    private fun store(workspace:RepositoryWorkspace)=ScopedFeedbackStore(dao,workspace)
    private fun scopeOf(draft:FeedbackDraft):RepositoryWorkspace {
        require(draft.context.accountId.startsWith("github-user:") && draft.context.repositoryId.startsWith("github-repo:"))
        return RepositoryWorkspace(draft.context.accountId.removePrefix("github-user:").toLong(),
            draft.context.repositoryId.removePrefix("github-repo:").toLong())
    }
    init {
        viewModelScope.launch {
            for(signal in wake) lock.withLock { drain() }
        }
    }
    private suspend fun drain() {
        while(true) {
            val draft=pending.take() ?: break
            val ok=try { store(scopeOf(draft)).save(draft) }
                catch(cancel:CancellationException) { throw cancel }
                catch(_:Exception) { false }
            if(ok) failed.remove(draft.id) else failed[draft.id]=draft
            val current=_state.value
            if(current.lease?.workspace?.owns(draft.context)==true)
                _state.value=current.copy(editor=current.editor.saved(draft.id,draft.revision,ok))
        }
    }
    private fun enqueue(draft:FeedbackDraft) {
        pending.offer(draft)
        wake.trySend(Unit)
    }
    fun activate(lease:EditorLease,context:FeedbackContext) {
        require(lease.workspace.owns(context))
        if(_state.value.lease==lease) return
        _state.value=ScopedTextState(lease)
        load(lease,context)
    }
    fun deactivate(lease:EditorLease) {
        if(_state.value.lease==lease) _state.value=ScopedTextState()
        flush()
    }
    private fun load(lease:EditorLease,context:FeedbackContext) {
        viewModelScope.launch {
            lock.withLock {
                if(_state.value.lease!=lease) return@withLock
                try {
                    drain()
                    if(_state.value.lease!=lease) return@withLock
                    val storage=store(lease.workspace)
                    val unsaved=failed.values.filter { lease.workspace.owns(it.context) }
                    val items=mergedHistory(storage.list(),unsaved)
                    val draft=unsaved.maxByOrNull { it.updatedAt } ?: items.firstOrNull()
                        ?: storage.create(context,BuildConfig.VERSION_NAME)
                    if(_state.value.lease==lease) _state.value=ScopedTextState(lease,
                        FeedbackEditorState(draft,if(draft.id in failed) DraftSaveState.ERROR else DraftSaveState.SAVED_LOCAL),items)
                } catch(cancel:CancellationException) { throw cancel }
                catch(_:Exception) {
                    if(_state.value.lease==lease) _state.value=ScopedTextState(lease,FeedbackEditorState(saveState=DraftSaveState.ERROR))
                }
            }
        }
    }
    private fun mergedHistory(saved:List<FeedbackDraft>,unsaved:List<FeedbackDraft>)=
        (saved+unsaved).groupBy { it.id }.values.map { revisions -> revisions.maxByOrNull { it.revision }!! }
            .sortedByDescending { it.updatedAt }
    fun edit(lease:EditorLease,id:UUID?,text:String) {
        val current=_state.value
        if(current.lease!=lease || id==null || current.editor.draft?.id!=id) return
        val next=current.editor.edit(text,Instant.now())
        if(next==current.editor) return
        _state.value=current.copy(editor=next)
        next.draft?.let(::enqueue)
    }
    fun flush() { wake.trySend(Unit) }
    fun retry(lease:EditorLease,context:FeedbackContext) {
        val current=_state.value
        if(current.lease!=lease || !lease.workspace.owns(context)) return
        val draft=current.editor.draft
        if(draft==null) {
            _state.value=ScopedTextState(lease)
            load(lease,context)
        } else {
            _state.value=current.copy(editor=current.editor.copy(saveState=DraftSaveState.SAVING))
            enqueue(draft)
        }
    }
    fun history(lease:EditorLease) {
        viewModelScope.launch {
            lock.withLock {
                if(_state.value.lease!=lease) return@withLock
                try {
                    drain()
                    val items=mergedHistory(store(lease.workspace).list(),failed.values.filter { lease.workspace.owns(it.context) })
                    if(_state.value.lease==lease) _state.value=_state.value.copy(history=items,message="")
                } catch(cancel:CancellationException) { throw cancel }
                catch(_:Exception) {
                    if(_state.value.lease==lease) _state.value=_state.value.copy(message="No se pudo leer el historial.")
                }
            }
        }
    }
    fun open(lease:EditorLease,id:UUID) = switch(lease) {
        failed[id]?.takeIf { lease.workspace.owns(it.context) } ?: store(lease.workspace).read(id) ?: error("Draft unavailable")
    }
    fun create(lease:EditorLease,context:FeedbackContext) {
        if(!lease.workspace.owns(context)) return
        switch(lease) { store(lease.workspace).create(context,BuildConfig.VERSION_NAME) }
    }
    private fun switch(lease:EditorLease,read:suspend ()->FeedbackDraft) {
        val previous=_state.value
        if(previous.lease!=lease || previous.editor.saveState!=DraftSaveState.SAVED_LOCAL) return
        _state.value=previous.copy(editor=FeedbackEditorState(),message="")
        viewModelScope.launch {
            lock.withLock {
                if(_state.value.lease!=lease) return@withLock
                try {
                    drain()
                    val draft=read()
                    check(lease.workspace.owns(draft.context))
                    if(_state.value.lease==lease) _state.value=previous.copy(editor=FeedbackEditorState(draft,
                        if(draft.id in failed) DraftSaveState.ERROR else DraftSaveState.SAVED_LOCAL))
                } catch(cancel:CancellationException) { throw cancel }
                catch(_:Exception) {
                    if(_state.value.lease==lease) _state.value=previous.copy(message="No se pudo abrir la anotación.")
                }
            }
        }
    }
}

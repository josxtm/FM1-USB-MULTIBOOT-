package com.josxtm.visorpr.features.feedback

import android.app.Application
import android.net.Uri
import android.graphics.Bitmap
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
    val history:List<FeedbackDraft> = emptyList(),val message:String="",
    val attachments:List<LocalAttachment> = emptyList(),val mediaBusy:Boolean=false,val mediaMessage:String="")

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
    private fun media(workspace:RepositoryWorkspace)=ScopedAttachments(getApplication<Application>(),dao,workspace)
    private fun isCurrent(lease:EditorLease,id:UUID):Boolean {
        val current=_state.value
        return current.lease==lease && current.editor.draft?.let { it.id==id && lease.workspace.owns(it.context) }==true
    }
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
                    val attachments=media(lease.workspace).list(draft.id)
                    if(_state.value.lease==lease) _state.value=ScopedTextState(lease,
                        FeedbackEditorState(draft,if(draft.id in failed) DraftSaveState.ERROR else DraftSaveState.SAVED_LOCAL),items,
                        attachments=attachments)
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
    fun addAttachment(lease:EditorLease,id:UUID?,uri:Uri) =
        changeMedia(lease,id) { store,note -> store.add(note,uri) }
    fun addCapture(lease:EditorLease,id:UUID?,bitmap:Bitmap) =
        changeMedia(lease,id) { store,note -> store.capture(note,bitmap) }
    fun removeAttachment(lease:EditorLease,id:UUID?,key:String) =
        changeMedia(lease,id) { store,note -> store.remove(note,key) }

    private fun changeMedia(lease:EditorLease,id:UUID?,action:suspend (ScopedAttachments,UUID)->List<LocalAttachment>) {
        if(id==null || !isCurrent(lease,id) || _state.value.mediaBusy) return
        _state.value=_state.value.copy(mediaBusy=true,mediaMessage="")
        viewModelScope.launch {
            lock.withLock {
                // A request waiting for the lock is discarded if its editor has
                // gone away. An already accepted disk write stays in its original note.
                if(!isCurrent(lease,id)) return@withLock
                try {
                    drain()
                    if(!isCurrent(lease,id)) return@withLock
                    val items=action(media(lease.workspace),id)
                    if(isCurrent(lease,id)) _state.value=_state.value.copy(attachments=items)
                } catch(cancel:CancellationException) { throw cancel }
                catch(_:Exception) {
                    if(isCurrent(lease,id)) _state.value=_state.value.copy(mediaMessage="No se pudo procesar el archivo. Revisa tipo, tamaño o acceso.")
                } finally {
                    if(isCurrent(lease,id)) _state.value=_state.value.copy(mediaBusy=false)
                }
            }
        }
    }
    suspend fun reviewCandidate(lease:EditorLease,id:UUID,revision:Long,selected:Set<String>,
        repositoryName:String?):FeedbackBundle? {
        if(!isCurrent(lease,id)) return null
        return lock.withLock {
            val current=_state.value
            val draft=current.editor.draft ?: return@withLock null
            if(!isCurrent(lease,id) || draft.revision!=revision ||
                current.editor.saveState!=DraftSaveState.SAVED_LOCAL || current.mediaBusy) return@withLock null
            try {
                require(store(lease.workspace).read(id)==draft)
                val chosen=media(lease.workspace).reviewFiles(id,selected)
                val bundle=withContext(Dispatchers.IO) {
                    buildReviewCandidate(draft,FeedbackBuild(BuildConfig.VERSION_CODE,BuildConfig.SOURCE_COMMIT),
                        FeedbackConsent(true,selected.isNotEmpty(),repositoryName!=null),chosen,repositoryName)
                }
                val after=_state.value
                bundle.takeIf { isCurrent(lease,id) && after.editor.draft==draft &&
                    after.editor.saveState==DraftSaveState.SAVED_LOCAL && !after.mediaBusy &&
                    after.attachments==current.attachments }
            } catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) { null }
        }
    }
    private fun reviewedQueue(lease:EditorLease,binding:FeedbackAppBinding)=
        ReviewedFeedbackQueue(getApplication<Application>().filesDir,lease.workspace,binding)

    suspend fun reviewSyncStatus(lease:EditorLease,id:UUID,hash:String,binding:FeedbackAppBinding,
        scopeCurrent:()->Boolean):FeedbackSyncStatus? {
        if(!isCurrent(lease,id) || !scopeCurrent()) return null
        val result=withContext(Dispatchers.IO) {
            reviewedQueue(lease,binding).status(id,hash,Instant.now())
        }
        return result.takeIf { isCurrent(lease,id) && scopeCurrent() }
    }

    suspend fun stageReviewed(lease:EditorLease,id:UUID,revision:Long,selected:Set<String>,
        repositoryName:String?,expectedHash:String,binding:FeedbackAppBinding,explicitConsent:Boolean,
        scopeCurrent:()->Boolean):FeedbackSyncStatus? {
        if(!explicitConsent || !isCurrent(lease,id) || !scopeCurrent()) return null
        return lock.withLock {
            val current=_state.value
            val draft=current.editor.draft ?: return@withLock null
            if(!isCurrent(lease,id) || draft.revision!=revision ||
                current.editor.saveState!=DraftSaveState.SAVED_LOCAL || current.mediaBusy || !scopeCurrent()) return@withLock null
            try {
                require(store(lease.workspace).read(id)==draft)
                val chosen=media(lease.workspace).reviewFiles(id,selected)
                val bundle=withContext(Dispatchers.IO) {
                    buildReviewCandidate(draft,FeedbackBuild(BuildConfig.VERSION_CODE,BuildConfig.SOURCE_COMMIT),
                        FeedbackConsent(true,selected.isNotEmpty(),repositoryName!=null),chosen,repositoryName)
                }
                val after=_state.value
                if(!isCurrent(lease,id) || after.editor.draft!=draft ||
                    after.editor.saveState!=DraftSaveState.SAVED_LOCAL || after.mediaBusy ||
                    after.attachments!=current.attachments || !scopeCurrent() ||
                    bundle.manifest.hash!=expectedHash) return@withLock null
                // An accepted local disk write stays in its original scope.
                // No network access, and no UI result after scope changes.
                val result=withContext(Dispatchers.IO) {
                    val queue=reviewedQueue(lease,binding)
                    if(queue.stageReviewed(lease,draft,bundle,expectedHash,true,Instant.now()))
                        queue.status(id,expectedHash,Instant.now())
                    else null
                }
                result.takeIf { isCurrent(lease,id) && scopeCurrent() }
            } catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) { null }
        }
    }

    /** A manual, separately authorized delivery of a previously reviewed
     * immutable envelope. No automatic transfer, no credential in the VM. */
    internal suspend fun deliverReviewed(lease:EditorLease,id:UUID,revision:Long,selected:Set<String>,
        repositoryName:String?,expectedHash:String,binding:FeedbackAppBinding,
        scopeCurrent:()->Boolean,
        transportFor:(suspend ()->Boolean)->PrivateFeedbackTransport?):FeedbackSyncStatus? {
        if(!isCurrent(lease,id) || !scopeCurrent()) return null
        return lock.withLock {
            val current=_state.value
            val draft=current.editor.draft ?: return@withLock null
            fun currentEditor():Boolean {
                val now=_state.value
                return isCurrent(lease,id) && now.editor.draft==draft &&
                    now.editor.saveState==DraftSaveState.SAVED_LOCAL && !now.mediaBusy &&
                    now.attachments==current.attachments && scopeCurrent()
            }
            if(draft.revision!=revision || !currentEditor()) return@withLock null
            try {
                require(store(lease.workspace).read(id)==draft)
                val chosen=media(lease.workspace).reviewFiles(id,selected)
                val bundle=withContext(Dispatchers.IO) {
                    buildReviewCandidate(draft,FeedbackBuild(BuildConfig.VERSION_CODE,BuildConfig.SOURCE_COMMIT),
                        FeedbackConsent(true,selected.isNotEmpty(),repositoryName!=null),chosen,repositoryName)
                }
                if(bundle.manifest.hash!=expectedHash || !currentEditor()) return@withLock null
                val checkScope:suspend ()->Boolean={withContext(Dispatchers.Main.immediate) { currentEditor() }}
                val transport=transportFor(checkScope) ?: return@withLock null
                val result=withContext(Dispatchers.IO) {
                    val queue=reviewedQueue(lease,binding)
                    if(!checkScope()) return@withContext null
                    queue.attemptReviewed(id,expectedHash,transport)
                }
                result.takeIf { currentEditor() }
            } catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) { FeedbackSyncStatus.ReviewRequired.takeIf { currentEditor() } }
        }
    }

    suspend fun preview(lease:EditorLease,id:UUID,key:String):Bitmap? {
        if(!isCurrent(lease,id)) return null
        return lock.withLock {
            if(!isCurrent(lease,id)) return@withLock null
            val bitmap=try { media(lease.workspace).preview(id,key) }
                catch(cancel:CancellationException) { throw cancel }
                catch(_:Exception) { null }
            bitmap.takeIf { isCurrent(lease,id) }
        }
    }
    private fun switch(lease:EditorLease,read:suspend ()->FeedbackDraft) {
        val previous=_state.value
        if(previous.lease!=lease || previous.editor.saveState!=DraftSaveState.SAVED_LOCAL || previous.mediaBusy) return
        _state.value=previous.copy(editor=FeedbackEditorState(),message="",attachments=emptyList(),mediaMessage="")
        viewModelScope.launch {
            lock.withLock {
                if(_state.value.lease!=lease) return@withLock
                try {
                    drain()
                    val draft=read()
                    check(lease.workspace.owns(draft.context))
                    val attachments=media(lease.workspace).list(draft.id)
                    if(_state.value.lease==lease) _state.value=previous.copy(editor=FeedbackEditorState(draft,
                        if(draft.id in failed) DraftSaveState.ERROR else DraftSaveState.SAVED_LOCAL),
                        attachments=attachments,mediaBusy=false,mediaMessage="")
                } catch(cancel:CancellationException) { throw cancel }
                catch(_:Exception) {
                    if(_state.value.lease==lease) _state.value=previous.copy(message="No se pudo abrir la anotación.")
                }
            }
        }
    }
}

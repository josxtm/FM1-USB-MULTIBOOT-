package com.josxtm.visorpr.features.repositories

import android.os.SystemClock
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.core.github.*
import kotlinx.coroutines.*
import java.time.Instant
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

data class RepositoryAccessState(
    val loading: Boolean = false,val userCode: String? = null,val message: String = "",
    val repositories: List<AuthorizedRepository> = emptyList(),val connected: Boolean = false,
    val selectedId: Long? = null,val favorites: Set<Long> = emptySet(),
    val pullSnapshot: PullSnapshot? = null, val pullLoading: Boolean = false,
    val pullMessage: String = "", val checks: PullChecks? = null, val checkLoading: Boolean = false,
    val account: GitHubAccount? = null, val sessionId: Long? = null,
    val readerAppId:Long?=null, val readerClientId:String?=null,
    val checksByPull:Map<Int,PullChecks> = emptyMap(),val monitorLoading:Boolean=false,
    val monitorCheckedAt:Instant?=null,val monitorRetryAt:Instant?=null
)
class RepositoryAccessViewModel : ViewModel() {
    private val _state=MutableStateFlow(RepositoryAccessState())
    val state=_state.asStateFlow()
    private var job: Job?=null
    private var generation=0L
    private var pullJob: Job?=null
    private var checkJob: Job?=null
    private var readGeneration=0L
    private var monitorJob:Job?=null
    private var monitorVisible=false
    private fun cancelPullReads() {
        readGeneration++
        pullJob?.cancel(); pullJob=null
        checkJob?.cancel(); checkJob=null
        monitorJob?.cancel(); monitorJob=null
    }
    private var token: UserAccessToken?=null
    private var activeClientId:String?=null
    private var expiresAt=0L
    private var expiration: Job?=null
    private val auth: DeviceAuthorization=GitHubDeviceAuthorization()
    fun connect(clientId:String) {
        if(!validClientId(clientId)) {
            disconnect()
            _state.value=RepositoryAccessState(message="Introduce el Client ID público de tu GitHub App de lectura.")
            return
        }
        disconnect()
        val attempt=generation
        activeClientId=clientId
        _state.value=RepositoryAccessState(loading=true,message="Solicitando autorización…")
        job=viewModelScope.launch {
            try {
                val grant=auth.begin(clientId)
                val deadline=SystemClock.elapsedRealtime()+grant.expiresSeconds*1000
                var interval=grant.intervalSeconds
                _state.value=RepositoryAccessState(loading=true,userCode=grant.userCode,message="Autoriza la aplicación en GitHub.")
                while(SystemClock.elapsedRealtime()<deadline) {
                    delay(minOf(interval*1000,(deadline-SystemClock.elapsedRealtime()).coerceAtLeast(0)))
                    if(SystemClock.elapsedRealtime()>=deadline) break
                    when(val response=auth.poll(clientId,grant)) {
                        DevicePoll.Pending -> Unit
                        DevicePoll.SlowDown -> interval=nextPollInterval(interval,response)
                        DevicePoll.Expired -> break
                        DevicePoll.Denied -> {
                            if(generation==attempt) _state.value=RepositoryAccessState(message="Autorización denegada.")
                            return@launch
                        }
                        is DevicePoll.Authorized -> {
                            if(generation!=attempt) return@launch
                            token=response.token
                            expiresAt=SystemClock.elapsedRealtime()+(response.token.expiresSeconds ?: 3600L)*1000
                            scheduleExpiry(attempt)
                            _state.value=RepositoryAccessState(loading=true,connected=true,message="Consultando repositorios autorizados…")
                            loadDirectory(attempt,response.token)
                            return@launch
                        }
                    }
                }
                if(generation==attempt) _state.value=RepositoryAccessState(message="Código caducado. Inicia otra autorización.")
            } catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) {
                if(generation==attempt) {
                    token=null; expiration?.cancel()
                    _state.value=RepositoryAccessState(message="No se pudo autorizar o leer GitHub. Revisa instalación, permisos y conexión.")
                }
            }
        }
    }
    private fun scheduleExpiry(attempt:Long) {
        expiration?.cancel()
        expiration=viewModelScope.launch {
            delay((expiresAt-SystemClock.elapsedRealtime()).coerceAtLeast(0))
            if(generation==attempt) {
                disconnect()
                _state.value=RepositoryAccessState(message="Sesión caducada. Vuelve a conectar.")
            }
        }
    }
    private suspend fun loadDirectory(attempt:Long,credential:UserAccessToken) {
        val transport=GitHubInstallationTransport(token = {
            check(generation==attempt && SystemClock.elapsedRealtime()<expiresAt)
            credential.value
        })
        val account=readGitHubAccount(transport)
        val items=RepositoryDirectory(GitHubInstallationReader(transport)).list()
        val appId=try { readSingleAppId(transport) }
            catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) { null }
        val confirmed=readGitHubAccount(transport)
        require(confirmed.id==account.id) { "Account changed during directory query" }
        if(generation!=attempt || SystemClock.elapsedRealtime()>=expiresAt) return
        val old=_state.value
        require(old.account == null || old.account.id == confirmed.id) { "Account changed during session" }
        _state.value=old.copy(loading=false,repositories=items,connected=true,userCode=null,account=confirmed,sessionId=attempt,
            readerAppId=appId,readerClientId=activeClientId,
            selectedId=old.selectedId?.takeIf { id -> items.any { it.id==id } },
            favorites=old.favorites.intersect(items.map { it.id }.toSet()),
            pullSnapshot=null,pullLoading=false,pullMessage="",checks=null,checkLoading=false,checksByPull=emptyMap(),monitorLoading=false,monitorCheckedAt=null,monitorRetryAt=null,
            message=if(items.isEmpty()) "No hay repositorios instalados y autorizados." else "Directorio autorizado · abre las PR del repositorio seleccionado")
    }
    fun refresh() {
        val credential=token ?: return
        if(_state.value.loading) return
        if(SystemClock.elapsedRealtime()>=expiresAt) { disconnect(); return }
        val attempt=generation
        cancelPullReads()
        _state.value=_state.value.copy(loading=true,message="Actualizando directorio…",pullSnapshot=null,pullLoading=false,pullMessage="",checks=null,checkLoading=false,checksByPull=emptyMap(),monitorLoading=false,monitorCheckedAt=null,monitorRetryAt=null)
        job=viewModelScope.launch {
            try { loadDirectory(attempt,credential) }
            catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) {
                if(generation==attempt) {
                    token=null; expiration?.cancel()
                    _state.value=RepositoryAccessState(message="No se pudo actualizar. Conecta de nuevo.")
                }
            }
        }
    }
    fun select(id:Long) {
        val old=_state.value
        if(old.connected && !old.loading && old.repositories.any { it.id==id } && old.selectedId!=id) {
            cancelPullReads()
            _state.value=old.copy(selectedId=id,pullSnapshot=null,pullLoading=false,pullMessage="",checks=null,checkLoading=false,checksByPull=emptyMap(),monitorLoading=false,monitorCheckedAt=null,monitorRetryAt=null)
        }
    }
    fun readPulls() {
        val old=_state.value
        val repository=old.repositories.firstOrNull { it.id==old.selectedId } ?: return
        val credential=token ?: return
        val account=old.account ?: return
        if(!old.connected || old.loading || old.pullLoading || old.monitorLoading || SystemClock.elapsedRealtime()>=expiresAt) return
        cancelPullReads()
        val attempt=generation
        val request=readGeneration
        _state.value=old.copy(pullSnapshot=null,pullLoading=true,pullMessage="Consultando GitHub…",checks=null,checkLoading=false,checksByPull=emptyMap(),monitorLoading=false,monitorCheckedAt=null,monitorRetryAt=null)
        pullJob=viewModelScope.launch {
            try {
                val transport=GitHubInstallationTransport(token = {
                    check(generation==attempt && readGeneration==request && SystemClock.elapsedRealtime()<expiresAt)
                    credential.value
                }, repository = repository)
                require(readGitHubAccount(transport).id==account.id)
                val snapshot=RepositoryPullReader(repository,transport).readPulls()
                require(readGitHubAccount(transport).id==account.id)
                if(generation==attempt && readGeneration==request && _state.value.account?.id==account.id && _state.value.selectedId==repository.id && SystemClock.elapsedRealtime()<expiresAt)
                    _state.value=_state.value.copy(pullSnapshot=snapshot,pullLoading=false,pullMessage="")
            } catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) {
                if(generation==attempt && readGeneration==request)
                    _state.value=_state.value.copy(pullLoading=false,pullMessage="No se pudieron leer las PR. Comprueba permisos y conexión.")
            }
        }
    }
    fun readChecks(number:Int) {
        val old=_state.value
        val snapshot=old.pullSnapshot ?: return
        val account=old.account ?: return
        val pull=snapshot.pulls.firstOrNull { it.number==number } ?: return
        val credential=token ?: return
        if(!old.connected || old.pullLoading || old.checkLoading || old.monitorLoading || old.selectedId!=snapshot.repository.id || SystemClock.elapsedRealtime()>=expiresAt) return
        checkJob?.cancel()
        val attempt=generation
        val request=readGeneration
        _state.value=old.copy(checks=null,checkLoading=true,pullMessage="")
        checkJob=viewModelScope.launch {
            try {
                val transport=GitHubInstallationTransport(token = {
                    check(generation==attempt && readGeneration==request && SystemClock.elapsedRealtime()<expiresAt)
                    credential.value
                }, repository = snapshot.repository)
                require(readGitHubAccount(transport).id==account.id)
                val checks=RepositoryPullReader(snapshot.repository,transport).readChecks(pull)
                require(readGitHubAccount(transport).id==account.id)
                if(generation==attempt && readGeneration==request && _state.value.account?.id==account.id && _state.value.selectedId==snapshot.repository.id && SystemClock.elapsedRealtime()<expiresAt)
                    _state.value=_state.value.copy(checks=checks,checkLoading=false,checksByPull=_state.value.checksByPull+(checks.number to checks))
            } catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) {
                if(generation==attempt && readGeneration==request)
                    _state.value=_state.value.copy(checkLoading=false,pullMessage="Checks no disponibles. No se puede determinar el CI.")
            }
        }
    }
    fun setMonitorVisible(visible:Boolean) {
        if(monitorVisible==visible) return
        monitorVisible=visible
        if(!visible && _state.value.monitorLoading) {
            readGeneration++
            monitorJob?.cancel()
            monitorJob=null
            _state.value=_state.value.copy(monitorLoading=false)
        }
    }

    // Only the foreground viewer calls this; never authorize implicitly or retain
    // credentials on disk. Existing in-memory content is hidden on failure.
    fun refreshMonitor() {
        val old=_state.value
        val repository=old.repositories.firstOrNull { it.id==old.selectedId } ?: return
        val credential=token ?: return
        val account=old.account ?: return
        if(!monitorVisible || !old.connected || old.loading || old.pullLoading || old.checkLoading || old.monitorLoading ||
            SystemClock.elapsedRealtime()>=expiresAt || old.monitorRetryAt?.isAfter(Instant.now())==true) return
        cancelPullReads()
        val attempt=generation
        val request=readGeneration
        _state.value=old.copy(monitorLoading=true,pullMessage="")
        monitorJob=viewModelScope.launch {
            fun current()=monitorVisible && generation==attempt && readGeneration==request &&
                _state.value.account?.id==account.id && _state.value.selectedId==repository.id &&
                SystemClock.elapsedRealtime()<expiresAt
            try {
                val transport=GitHubInstallationTransport(token={
                    check(current())
                    credential.value
                },repository=repository)
                require(readGitHubAccount(transport).id==account.id)
                val reader=RepositoryPullReader(repository,transport)
                val snapshot=reader.readPulls()
                require(readGitHubAccount(transport).id==account.id)
                if(!current()) return@launch
                // Publish the verified PR list before the checks complete. Never
                // attach a check from a prior SHA or a different PR.
                val previous=_state.value.checksByPull
                val matching=snapshot.pulls.mapNotNull { p ->
                    previous[p.number]?.takeIf { it.headSha==p.headSha }?.let { p.number to it }
                }.toMap()
                _state.value=_state.value.copy(pullSnapshot=snapshot,checksByPull=matching,checks=null)
                val batch=withTimeoutOrNull(45_000) { reader.readCheckBatch(snapshot) }
                if(batch==null) {
                    if(current()) _state.value=_state.value.copy(monitorLoading=false,checksByPull=emptyMap(),
                        pullMessage="Tiempo de consulta de checks agotado; CI desconocido.")
                    return@launch
                }
                require(readGitHubAccount(transport).id==account.id)
                if(current()) _state.value=_state.value.copy(checksByPull=batch,monitorLoading=false,
                    monitorCheckedAt=Instant.now(),monitorRetryAt=null,
                    pullMessage=if(batch.size<snapshot.pulls.size) "Algunos checks no están disponibles." else "")
            } catch(cancel:CancellationException) { throw cancel }
            catch(failure:Exception) {
                if(current()) {
                    val retry=(failure as? GitHubReadFailure)?.retryAt
                    _state.value=_state.value.copy(pullSnapshot=null,checks=null,checksByPull=emptyMap(),
                        monitorLoading=false,monitorCheckedAt=null,monitorRetryAt=retry,
                        pullMessage="Consulta no verificable; datos ocultos. Reintento cuando sea posible.")
                }
            }
        }
    }

    fun closePulls() {
        cancelPullReads()
        _state.value=_state.value.copy(pullSnapshot=null,pullLoading=false,pullMessage="",checks=null,checkLoading=false,checksByPull=emptyMap(),monitorLoading=false,monitorCheckedAt=null,monitorRetryAt=null)
    }
    fun favorite(id:Long) {
        val old=_state.value
        if(old.connected && old.repositories.any { it.id==id })
            _state.value=old.copy(favorites=if(id in old.favorites) old.favorites-id else old.favorites+id)
    }
    fun disconnect() {
        generation++
        cancelPullReads()
        job?.cancel(); job=null
        expiration?.cancel(); expiration=null
        token=null; expiresAt=0; activeClientId=null
        _state.value=RepositoryAccessState()
    }
    fun dismiss() {
        if(!_state.value.connected) disconnect()
    }
}

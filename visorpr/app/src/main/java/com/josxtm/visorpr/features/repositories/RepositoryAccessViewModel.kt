package com.josxtm.visorpr.features.repositories

import android.os.SystemClock
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.core.github.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

data class RepositoryAccessState(
    val loading: Boolean = false,val userCode: String? = null,val message: String = "",
    val repositories: List<AuthorizedRepository> = emptyList(),val connected: Boolean = false,
    val selectedId: Long? = null,val favorites: Set<Long> = emptySet()
)
class RepositoryAccessViewModel : ViewModel() {
    private val _state=MutableStateFlow(RepositoryAccessState())
    val state=_state.asStateFlow()
    private var job: Job?=null
    private var generation=0L
    private var token: UserAccessToken?=null
    private var expiresAt=0L
    private var expiration: Job?=null
    private val auth: DeviceAuthorization=GitHubDeviceAuthorization()
    fun connect(clientId:String) {
        if(!validClientId(clientId)) {
            _state.value=RepositoryAccessState(message="Introduce el Client ID público de tu GitHub App de lectura.")
            return
        }
        disconnect()
        val attempt=generation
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
        val directory=RepositoryDirectory(GitHubInstallationReader(GitHubInstallationTransport {
            check(generation==attempt && SystemClock.elapsedRealtime()<expiresAt)
            credential.value
        }))
        val items=directory.list()
        if(generation!=attempt || SystemClock.elapsedRealtime()>=expiresAt) return
        val old=_state.value
        _state.value=old.copy(loading=false,repositories=items,connected=true,userCode=null,
            selectedId=old.selectedId?.takeIf { id -> items.any { it.id==id } },
            favorites=old.favorites.intersect(items.map { it.id }.toSet()),
            message=if(items.isEmpty()) "No hay repositorios instalados y autorizados." else "Directorio autorizado · visor aún en modo histórico")
    }
    fun refresh() {
        val credential=token ?: return
        if(_state.value.loading) return
        if(SystemClock.elapsedRealtime()>=expiresAt) { disconnect(); return }
        val attempt=generation
        _state.value=_state.value.copy(loading=true,message="Actualizando directorio…")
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
        if(old.connected && !old.loading && old.repositories.any { it.id==id })
            _state.value=old.copy(selectedId=id)
    }
    fun favorite(id:Long) {
        val old=_state.value
        if(old.connected && old.repositories.any { it.id==id })
            _state.value=old.copy(favorites=if(id in old.favorites) old.favorites-id else old.favorites+id)
    }
    fun disconnect() {
        generation++
        job?.cancel(); job=null
        expiration?.cancel(); expiration=null
        token=null; expiresAt=0
        _state.value=RepositoryAccessState()
    }
    fun dismiss() {
        if(!_state.value.connected) disconnect()
    }
}

package com.josxtm.visorpr.features.feedback

import android.os.SystemClock
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.core.github.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

data class FeedbackReaderIdentity(val accountId:Long,val sessionId:Long,val appId:Long,val clientId:String) {
    init { require(accountId>0 && sessionId>=0 && appId>0 && validClientId(clientId)) }
}
data class FeedbackAuthorizationConfig(val clientId:String,val appId:Long,val repositoryId:Long,
    val installationId:Long,val branch:String) {
    fun binding(reader:FeedbackReaderIdentity):FeedbackAppBinding {
        require(validClientId(clientId) && clientId!=reader.clientId)
        require(appId!=reader.appId)
        return FeedbackAppBinding(ApprovedFeedbackDestination(repositoryId,installationId,branch),
            reader.accountId,appId,reader.appId)
    }
}
enum class FeedbackAuthorizationPhase { DISCONNECTED, REQUESTING, WAITING, VERIFYING, VERIFIED, ERROR }
data class FeedbackAuthorizationState(val phase:FeedbackAuthorizationPhase=FeedbackAuthorizationPhase.DISCONNECTED,
    val userCode:String?=null,val message:String="",val destination:ApprovedFeedbackDestination?=null,
    val verificationId:java.util.UUID?=null)

internal fun feedbackLease(reader:FeedbackReaderIdentity,config:FeedbackAuthorizationConfig,
    token:UserAccessToken,elapsed:()->Long={SystemClock.elapsedRealtime()}):FeedbackWriteLease {
    val duration=requireNotNull(token.expiresSeconds) { "Expiring App B token required" }
    return FeedbackWriteLease(config.binding(reader),token.value,duration,elapsed)
}

/** The state contains no token. The reader session is an independent input;
 * a changed account, session or application invalidates the writer. */
class FeedbackAuthorizationViewModel:ViewModel() {
    private val _state=MutableStateFlow(FeedbackAuthorizationState())
    val state=_state.asStateFlow()
    private val auth:DeviceAuthorization=GitHubDeviceAuthorization()
    private var reader:FeedbackReaderIdentity?=null
    private var generation=0L
    private var work:Job?=null
    private var expiry:Job?=null
    private var lease:FeedbackWriteLease?=null

    fun updateReader(identity:FeedbackReaderIdentity?) {
        if(reader==identity) return
        disconnect()
        reader=identity
    }
    fun connect(config:FeedbackAuthorizationConfig) {
        disconnect()
        val origin=reader ?: run {
            _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.ERROR,message="Conecta primero el lector GitHub verificado.")
            return
        }
        try { config.binding(origin) } catch(_:IllegalArgumentException) {
            _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.ERROR,message="Configuración inválida o aplicación lectora reutilizada.")
            return
        }
        val attempt=generation
        _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.REQUESTING,message="Solicitando código para App B…")
        work=viewModelScope.launch {
            var candidate:FeedbackWriteLease?=null
            try {
                val grant=auth.begin(config.clientId)
                val deadline=SystemClock.elapsedRealtime()+grant.expiresSeconds*1000
                var interval=grant.intervalSeconds
                if(generation!=attempt || reader!=origin) return@launch
                _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.WAITING,grant.userCode,"Autoriza únicamente la aplicación de Feedback.")
                while(SystemClock.elapsedRealtime()<deadline) {
                    delay(minOf(interval*1000,(deadline-SystemClock.elapsedRealtime()).coerceAtLeast(0)))
                    if(SystemClock.elapsedRealtime()>=deadline) break
                    when(val result=auth.poll(config.clientId,grant)) {
                        DevicePoll.Pending -> Unit
                        DevicePoll.SlowDown -> interval=nextPollInterval(interval,result)
                        DevicePoll.Expired,DevicePoll.Denied -> break
                        is DevicePoll.Authorized -> {
                            if(generation!=attempt || reader!=origin) return@launch
                            val started=SystemClock.elapsedRealtime()
                            val issued=feedbackLease(origin,config,result.token)
                            candidate=issued
                            // Verification is deliberately GET-only. No payload or note leaves the app.
                            _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.VERIFYING,message="Verificando destino privado y permisos…")
                            val observation=inspectFeedbackAuthorization(issued)
                            check(mayDeliver(issued.binding.destination,observation))
                            issued.credential()
                            if(generation!=attempt || reader!=origin) return@launch
                            lease=issued
                            candidate=null
                            _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.VERIFIED,
                                message="Destino verificado por lectura; entrega manual disponible tras revisar el paquete.",destination=issued.binding.destination,
                                verificationId=java.util.UUID.randomUUID())
                            expiry=viewModelScope.launch {
                                val lifetime=requireNotNull(result.token.expiresSeconds)*1000
                                delay((lifetime-(SystemClock.elapsedRealtime()-started)).coerceAtLeast(0))
                                if(generation==attempt) {
                                    disconnect()
                                    _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.ERROR,message="Autorización de Feedback caducada.")
                                }
                            }
                            return@launch
                        }
                    }
                }
                if(generation==attempt) _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.ERROR,message="Código caducado o autorización denegada.")
            } catch(cancel:CancellationException) { throw cancel }
            catch(_:Exception) {
                if(generation==attempt) {
                    lease?.revoke(); lease=null
                    _state.value=FeedbackAuthorizationState(FeedbackAuthorizationPhase.ERROR,message="No se pudo verificar App B, instalación, cuenta o repositorio privado.")
                }
            } finally { candidate?.revoke() }
        }
    }
    internal fun verifiedBinding(identity:FeedbackReaderIdentity?,verificationId:java.util.UUID?):FeedbackAppBinding? {
        if(identity==null || reader!=identity || verificationId==null ||
            _state.value.phase!=FeedbackAuthorizationPhase.VERIFIED ||
            _state.value.verificationId!=verificationId) return null
        val current=lease ?: return null
        return runCatching { current.credential(); current.binding }.getOrNull()
    }
    internal fun verifiedTransport(identity:FeedbackReaderIdentity?,verificationId:java.util.UUID?,
        note:java.util.UUID,stillAuthorized:suspend ()->Boolean):PrivateFeedbackTransport? {
        if(verifiedBinding(identity,verificationId)==null) return null
        val current=lease ?: return null
        return GuardedFeedbackTransport(privateFeedbackTransport(current,note,stillAuthorized),stillAuthorized)
    }
    fun disconnect() {
        generation++
        work?.cancel();work=null
        expiry?.cancel();expiry=null
        lease?.revoke();lease=null
        _state.value=FeedbackAuthorizationState()
    }
    override fun onCleared() {
        disconnect()
        super.onCleared()
    }
}

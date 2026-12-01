package com.josxtm.visorpr.features.viewer

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.adapters.fm1.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

data class Fm1QueryState(val loading:Boolean=false,val snapshot:Fm1CurrentSnapshot?=null,val message:String="")
class Fm1QueryViewModel:ViewModel() {
    private val reader=Fm1CurrentReader(GitHubFm1PublicTransport())
    private val _state=MutableStateFlow(Fm1QueryState())
    val state=_state.asStateFlow()
    fun refresh() {
        if(_state.value.loading) return
        _state.value=Fm1QueryState(loading=true)
        viewModelScope.launch {
            try {
                _state.value=Fm1QueryState(snapshot=reader.read())
            } catch(cancel:CancellationException) { throw cancel }
            catch(failure:Fm1PublicReadFailure) {
                _state.value=Fm1QueryState(message="GitHub no disponible (HTTP ${failure.status}). Reintenta más tarde o elige FM1 histórico.")
            } catch(_:Exception) {
                _state.value=Fm1QueryState(message="Consulta no verificable. No se muestran datos incompletos. Reintenta o elige FM1 histórico.")
            }
        }
    }
}

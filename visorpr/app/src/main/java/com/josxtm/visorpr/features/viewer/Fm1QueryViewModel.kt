package com.josxtm.visorpr.features.viewer

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.adapters.fm1.*
import com.josxtm.visorpr.core.PacketEvent
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import java.time.Instant
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

val fm1PollingIntervals=listOf(60,120,300,600)
data class Fm1AnimationBatch(val id:Long,val events:List<PacketEvent>)
data class Fm1QueryState(val loading:Boolean=false,val snapshot:Fm1CurrentSnapshot?=null,val message:String="",
    val autoEnabled:Boolean=true,val intervalSeconds:Int=60,val newCount:Int=0,val batch:Fm1AnimationBatch?=null,val retryAt:Instant?=null)

// The prior graph must preserve event identity and the endpoints/kind of
// every edge that has already been referenced by an event.
fun newFm1Records(previous:Fm1CurrentSnapshot?,current:Fm1CurrentSnapshot):List<PacketEvent> {
    if(previous==null) return emptyList()
    val old=previous.result.graph
    val next=current.result.graph
    require(old.scope==next.scope)
    val oldEdges=old.edges.associateBy { it.id }
    val nextEdges=next.edges.associateBy { it.id }
    for(id in old.events.map { it.edgeId }.toSet()) {
        val a=oldEdges.getValue(id)
        val b=nextEdges[id] ?: error("Observed edge disappeared")
        require(a.source==b.source && a.target==b.target && a.kind==b.kind) { "Observed edge changed" }
    }
    return next.newEventsSince(old)
}
class Fm1QueryViewModel:ViewModel() {
    private val reader=Fm1CurrentReader(GitHubFm1PublicTransport())
    private val _state=MutableStateFlow(Fm1QueryState())
    val state=_state.asStateFlow()
    private var visible=false
    private var visibilityGeneration=0L
    private var serial=0L
    private var request:Job?=null
    fun setVisible(value:Boolean) {
        if(visible==value) return
        visible=value
        visibilityGeneration++
        if(!value) {
            request?.cancel()
            request=null
            _state.value=_state.value.copy(loading=false,batch=null,newCount=0)
        } else if(_state.value.autoEnabled) refresh()
    }
    fun setInterval(seconds:Int) {
        if(seconds in fm1PollingIntervals) _state.value=_state.value.copy(intervalSeconds=seconds)
    }
    fun setAuto(enabled:Boolean) {
        _state.value=_state.value.copy(autoEnabled=enabled)
        if(enabled && visible) refresh()
    }
    fun finishAnimation(id:Long) {
        if(_state.value.batch?.id==id) _state.value=_state.value.copy(batch=null)
    }
    fun refresh() {
        val prior=_state.value
        if(!visible || prior.loading || prior.retryAt?.isAfter(Instant.now())==true) return
        val generation=visibilityGeneration
        _state.value=prior.copy(loading=true,message="",newCount=0,batch=null)
        request=viewModelScope.launch {
            try {
                val snapshot=reader.read(prior.snapshot)
                if(!visible || visibilityGeneration!=generation) return@launch
                val events=newFm1Records(prior.snapshot,snapshot)
                val animate=visible && visibilityGeneration==generation
                _state.value=_state.value.copy(loading=false,snapshot=snapshot,message="",retryAt=null,
                    newCount=if(animate) events.size else 0,
                    batch=if(animate && events.isNotEmpty()) Fm1AnimationBatch(++serial,events.takeLast(12)) else null)
            } catch(cancel:CancellationException) { throw cancel }
            catch(failure:Fm1PublicReadFailure) {
                val reason=if(failure.status in setOf(403,429)) "Límite o acceso GitHub (HTTP ${failure.status})."
                    else "GitHub no disponible (HTTP ${failure.status})."
                if(visibilityGeneration!=generation) return@launch
                _state.value=_state.value.copy(loading=false,batch=null,retryAt=failure.retryAt,
                    message="$reason Última revisión verificada; reintento automático cuando sea posible.")
            } catch(_:Exception) {
                if(visibilityGeneration!=generation) return@launch
                _state.value=_state.value.copy(loading=false,batch=null,
                    message="Consulta no verificable; se conserva la última revisión verificada. Se reintentará.")
            }
        }
    }
}

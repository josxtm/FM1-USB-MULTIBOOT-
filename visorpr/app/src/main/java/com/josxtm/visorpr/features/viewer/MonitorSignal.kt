package com.josxtm.visorpr.features.viewer

import androidx.compose.ui.graphics.Color
import com.josxtm.visorpr.adapters.fm1.Fm1ModuleStatus
import com.josxtm.visorpr.core.PrLifecycle
import com.josxtm.visorpr.core.github.ObservedPull
import com.josxtm.visorpr.core.github.PullChecks
import java.time.Instant
import java.time.Duration

enum class MonitorSignal(val color:Color,val label:String) {
    RUNNING(Color(0xFFE0B43D),"En ejecución"),
    STALE(Color(0xFFE45757),"+1 h"),
    ERROR(Color(0xFFE45757),"Error"),
    OK(Color(0xFF35B879),"OK"),
    UNKNOWN(Color(0xFF87938E),"Sin datos")
}
private fun stale(at:Instant,now:Instant)=Duration.between(at,now)>Duration.ofHours(1)

fun moduleSignal(status:Fm1ModuleStatus?,now:Instant):MonitorSignal {
    if(status==null || status.updatedAt.isAfter(now)) return MonitorSignal.UNKNOWN
    val state=status.publishedState.lowercase(java.util.Locale.ROOT)
    if(state in setOf("blocked","failed","error","failure")) return MonitorSignal.ERROR
    if(stale(status.updatedAt,now)) return MonitorSignal.STALE
    return when(state) {
        "in_progress","running" -> MonitorSignal.RUNNING
        "success","completed","done" -> MonitorSignal.OK
        else -> MonitorSignal.UNKNOWN
    }
}
fun prSignal(pull:ObservedPull,checks:PullChecks?,now:Instant):MonitorSignal {
    val current=matchingChecks(pull,checks)
    val runs=current?.runs.orEmpty()
    if(runs.any { it.status=="completed" && it.conclusion in setOf("failure","timed_out","action_required","startup_failure") })
        return MonitorSignal.ERROR
    // A successful HTTP query is not evidence that the PR state changed.
    val latest=(listOf(pull.updatedAt)+runs.flatMap { listOfNotNull(it.startedAt,it.completedAt) })
        .filter { !it.isAfter(now) }.maxOrNull() ?: return MonitorSignal.UNKNOWN
    if(stale(latest,now) && pull.lifecycle in setOf(PrLifecycle.OPEN,PrLifecycle.DRAFT))
        return MonitorSignal.STALE
    if(current==null || current.observedAt.isAfter(now) || stale(current.observedAt,now)) return MonitorSignal.UNKNOWN
    if(runs.any { it.status in setOf("queued","in_progress","waiting","pending","requested") })
        return MonitorSignal.RUNNING
    if(!current.moreAvailable && runs.isNotEmpty() && runs.all { it.status=="completed" && it.conclusion=="success" })
        return MonitorSignal.OK
    return MonitorSignal.UNKNOWN
}

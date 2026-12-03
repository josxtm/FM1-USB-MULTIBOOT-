package com.josxtm.visorpr.features.viewer
import com.josxtm.visorpr.adapters.fm1.Fm1ModuleStatus
import com.josxtm.visorpr.core.PrLifecycle
import com.josxtm.visorpr.core.github.*
import org.junit.Assert.*
import org.junit.Test
import java.time.Instant

class MonitorSignalTest {
    private val now=Instant.parse("2026-12-03T22:00:00Z")
    private val pull=ObservedPull(7,"test","a","b","a".repeat(40),PrLifecycle.OPEN,now.minusSeconds(30))
    private fun check(status:String,conclusion:String?,partial:Boolean=false)=
        PullChecks(7,pull.headSha,now,listOf(ObservedCheck("build",status,conclusion)),partial)
    @Test fun greenRequiresCurrentCompleteChecks() {
        assertEquals(MonitorSignal.OK,prSignal(pull,check("completed","success"),now))
        assertEquals(MonitorSignal.UNKNOWN,prSignal(pull,check("completed","success",true),now))
        assertEquals(MonitorSignal.UNKNOWN,prSignal(pull,check("completed","success").copy(headSha="b".repeat(40)),now))
        assertEquals(MonitorSignal.UNKNOWN,prSignal(pull,null,now))
    }
    @Test fun runningAndStaleAndFailurePrecedence() {
        assertEquals(MonitorSignal.RUNNING,prSignal(pull,check("in_progress",null),now))
        val old=pull.copy(updatedAt=now.minusSeconds(3601))
        assertEquals(MonitorSignal.STALE,prSignal(old,check("in_progress",null),now))
        assertEquals(MonitorSignal.ERROR,prSignal(old,check("completed","failure"),now))
        assertEquals(MonitorSignal.RUNNING,prSignal(old,check("in_progress",null).copy(
            runs=listOf(ObservedCheck("build","in_progress",null,startedAt=now.minusSeconds(30)))),now))
    }
    @Test fun archivedAndModuleStatusDoNotPretendToBeActive() {
        assertEquals(MonitorSignal.UNKNOWN,prSignal(pull.copy(lifecycle=PrLifecycle.CLOSED,updatedAt=now.minusSeconds(7200)),null,now))
        val status=Fm1ModuleStatus("practice","in_progress",now.minusSeconds(60),"","","",emptyList(),"a".repeat(40))
        assertEquals(MonitorSignal.RUNNING,moduleSignal(status,now))
        assertEquals(MonitorSignal.STALE,moduleSignal(status.copy(updatedAt=now.minusSeconds(3601)),now))
        assertEquals(MonitorSignal.UNKNOWN,moduleSignal(null,now))
    }
}

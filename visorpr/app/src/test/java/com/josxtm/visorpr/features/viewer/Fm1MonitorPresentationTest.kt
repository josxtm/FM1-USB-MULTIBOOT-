package com.josxtm.visorpr.features.viewer
import com.josxtm.visorpr.adapters.fm1.Fm1ModuleStatus
import java.time.Instant
import org.junit.Assert.*
import org.junit.Test
class Fm1MonitorPresentationTest {
    private val now=Instant.parse("2026-12-03T22:00:00Z")
    @Test fun defaultPollingIsOneMinute() {
        assertTrue(Fm1QueryState().autoEnabled)
        assertEquals(60,Fm1QueryState().intervalSeconds)
    }
    @Test fun producerAgeIsIndependentOfSuccessfulPolling() {
        val status=Fm1ModuleStatus("practice","in_progress",now.minusSeconds(3600),"","","",emptyList(),"a".repeat(40))
        assertEquals("Antiguo · 1 h",fm1StatusLabel(status,now))
        assertEquals("En progreso · 30 s",fm1StatusLabel(status.copy(updatedAt=now.minusSeconds(30)),now))
        assertEquals("Sin estado",fm1StatusLabel(null,now))
    }
    @Test fun waitingDoesNotMeanPaused() {
        assertEquals("En espera",fm1StateLabel("waiting"))
        assertEquals("Desconocido",fm1StateLabel("other"))
    }
}

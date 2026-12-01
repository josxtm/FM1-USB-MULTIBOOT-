package com.josxtm.visorpr.core

import org.junit.Assert.assertEquals
import org.junit.Test

class StatusTest {
    private val evidence = Evidence("fixture:test", "2026-12-01T00:00:00Z")
    @Test fun noEvidenceMeansUnknown() {
        val s = normalizeStatus(StatusInput(reportedOperation = OperationalState.PAUSED))
        assertEquals(OperationalState.UNKNOWN, s.operation)
        assertEquals(CiState.UNKNOWN, s.ci)
        assertEquals(Validation.UNKNOWN, s.validation)
    }
    @Test fun ciPassedIsNotValidation() {
        val s = normalizeStatus(StatusInput(headSha = "a", ci = CiObservation("a", CiState.PASSED, evidence), review = ReviewState.REQUIRED))
        assertEquals(CiState.PASSED, s.ci)
        assertEquals(ReviewState.REQUIRED, s.review)
        assertEquals(Validation.UNKNOWN, s.validation)
    }
    @Test fun oldHeadIsNotCurrentCi() {
        assertEquals(CiState.UNKNOWN, normalizeStatus(StatusInput(headSha = "b", ci = CiObservation("a", CiState.PASSED, evidence))).ci)
    }
    @Test fun mergeDoesNotEraseFailure() {
        val s = normalizeStatus(StatusInput(PrLifecycle.MERGED, "a", CiObservation("a", CiState.FAILED, evidence)))
        assertEquals(PrLifecycle.MERGED, s.lifecycle)
        assertEquals(CiState.FAILED, s.ci)
    }
    @Test fun explicitPauseAndValidationAreSeparate() {
        val s = normalizeStatus(StatusInput(reportedOperation = OperationalState.PAUSED, operationEvidence = evidence, validationEvidence = evidence))
        assertEquals(OperationalState.PAUSED, s.operation)
        assertEquals(Validation.VERIFIED, s.validation)
    }
}

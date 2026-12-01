package com.josxtm.visorpr.core

enum class PrLifecycle { OPEN, DRAFT, CLOSED, MERGED, UNKNOWN }
enum class CiState { UNKNOWN, QUEUED, RUNNING, PASSED, FAILED, CANCELLED, SKIPPED }
enum class ReviewState { UNKNOWN, REQUIRED, CHANGES_REQUESTED, APPROVED, NOT_REQUIRED }
enum class OperationalState { UNKNOWN, ACTIVE, PAUSED, BLOCKED }
enum class Validation { UNKNOWN, VERIFIED }

data class Evidence(val reference: String, val observedAtUtc: String) {
    init { require(reference.isNotBlank()); require(observedAtUtc.isNotBlank()) }
}
data class CiObservation(val headSha: String, val state: CiState, val evidence: Evidence)
data class StatusInput(
    val lifecycle: PrLifecycle = PrLifecycle.UNKNOWN,
    val headSha: String? = null,
    val ci: CiObservation? = null,
    val review: ReviewState = ReviewState.UNKNOWN,
    val reportedOperation: OperationalState = OperationalState.UNKNOWN,
    val operationEvidence: Evidence? = null,
    val validationEvidence: Evidence? = null
)
data class StatusSnapshot(
    val lifecycle: PrLifecycle,
    val ci: CiState,
    val review: ReviewState,
    val operation: OperationalState,
    val validation: Validation
)

fun normalizeStatus(input: StatusInput): StatusSnapshot {
    val ci = input.ci
    val currentCi = if (input.headSha != null && ci?.headSha == input.headSha)
        ci.state else CiState.UNKNOWN
    return StatusSnapshot(
        lifecycle = input.lifecycle,
        ci = currentCi,
        review = input.review,
        operation = if (input.operationEvidence != null) input.reportedOperation else OperationalState.UNKNOWN,
        validation = if (input.validationEvidence != null) Validation.VERIFIED else Validation.UNKNOWN
    )
}

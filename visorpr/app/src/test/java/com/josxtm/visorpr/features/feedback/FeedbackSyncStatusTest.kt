package com.josxtm.visorpr.features.feedback

import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class FeedbackSyncStatusTest {
    private val now=Instant.parse("2026-12-02T00:00:00Z")
    private val hash="a".repeat(64)
    private val other="b".repeat(64)
    private val receipt=SyncReceiptEvidence(hash,"c".repeat(40))
    private fun status(current:String?=hash,pending:String?=null,proof:SyncReceiptEvidence?=null,
        attempt:SyncAttemptEvidence?=null,active:Boolean=false,at:Instant=now)=
        feedbackSyncStatus(current,pending,proof,attempt,active,at)
    @Test fun draftAndQueuedAreDistinct() {
        assertEquals(FeedbackSyncStatus.Draft,status())
        assertEquals(FeedbackSyncStatus.Queued,status(pending=hash))
    }
    @Test fun onlyExactReceiptConfirmsCurrentPackage() {
        assertEquals(FeedbackSyncStatus.Confirmed(receipt.commit),status(proof=receipt))
        assertEquals(FeedbackSyncStatus.ChangedSinceReview,status(current=other,proof=receipt))
        assertEquals(FeedbackSyncStatus.ChangedSinceReview,status(current=null,proof=receipt))
    }
    @Test fun restartNeverLooksLikeLiveSending() {
        val attempt=SyncAttemptEvidence(hash,1,SyncAttemptPhase.IN_FLIGHT)
        assertEquals(FeedbackSyncStatus.ReviewRequired,status(pending=hash,attempt=attempt))
        assertEquals(FeedbackSyncStatus.Sending,status(pending=hash,attempt=attempt,active=true))
    }
    @Test fun retryDeadlineAndLimitAreRespected() {
        val attempt=SyncAttemptEvidence(hash,2,SyncAttemptPhase.RETRY,now.plusSeconds(60))
        assertEquals(FeedbackSyncStatus.RetryScheduled(now.plusSeconds(60),2),status(pending=hash,attempt=attempt))
        assertEquals(FeedbackSyncStatus.RetryAvailable(2),status(pending=hash,attempt=attempt,at=now.plusSeconds(60)))
        assertEquals(FeedbackSyncStatus.ReviewRequired,status(pending=hash,attempt=attempt.copy(count=5)))
    }
    @Test fun inconsistentOrOrphanEvidenceNeedsReview() {
        assertEquals(FeedbackSyncStatus.ReviewRequired,status(pending=other,proof=receipt))
        val attempt=SyncAttemptEvidence(other,1,SyncAttemptPhase.IN_FLIGHT)
        assertEquals(FeedbackSyncStatus.ReviewRequired,status(pending=hash,attempt=attempt))
        assertEquals(FeedbackSyncStatus.ReviewRequired,status(attempt=attempt))
    }
    @Test fun changingPackageCannotReuseQueuedConsent() {
        assertEquals(FeedbackSyncStatus.ChangedSinceReview,status(current=other,pending=hash))
        assertEquals(FeedbackSyncStatus.ChangedSinceReview,status(current=null,pending=hash))
    }
}

package com.josxtm.visorpr.features.feedback

import java.time.Instant
import java.util.UUID
import org.junit.Assert.*
import org.junit.Test

class FeedbackDeliveryActionTest {
    private val identity=FeedbackDeliveryIdentity(UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),"a".repeat(64))
    @Test fun queuedAndReadyRetryOnly() {
        assertTrue(deliveryActionAllowed(FeedbackSyncStatus.Queued,true,true,false))
        assertTrue(deliveryActionAllowed(FeedbackSyncStatus.RetryAvailable(1),true,true,false))
        for (status in listOf(null,FeedbackSyncStatus.Draft,FeedbackSyncStatus.Sending,FeedbackSyncStatus.ReviewRequired,
            FeedbackSyncStatus.ChangedSinceReview,FeedbackSyncStatus.RetryScheduled(Instant.EPOCH,1),FeedbackSyncStatus.Confirmed("c".repeat(40))))
            assertFalse(deliveryActionAllowed(status,true,true,false))
    }
    @Test fun requiresVerificationExactPreviewAndIdle() {
        assertFalse(deliveryActionAllowed(FeedbackSyncStatus.Queued,false,true,false))
        assertFalse(deliveryActionAllowed(FeedbackSyncStatus.Queued,true,false,false))
        assertFalse(deliveryActionAllowed(FeedbackSyncStatus.Queued,true,true,true))
    }
    @Test fun consentIsSingleUse() {
        val action=FeedbackDeliveryAction()
        val ticket=action.begin(identity,FeedbackSyncStatus.Queued,true,true,false)!!
        assertTrue(action.confirm(ticket,identity,FeedbackSyncStatus.Queued,true,true,false,true))
        assertFalse(action.confirm(ticket,identity,FeedbackSyncStatus.Queued,true,true,false,true))
    }
    @Test fun staleSessionNoteOrHashCannotAuthorize() {
        val action=FeedbackDeliveryAction()
        for (changed in listOf(identity.copy(editor=UUID.randomUUID()),identity.copy(writerVerification=UUID.randomUUID()),
            identity.copy(note=UUID.randomUUID()),identity.copy(manifestHash="b".repeat(64)))) {
            val ticket=action.begin(identity,FeedbackSyncStatus.Queued,true,true,false)!!
            assertFalse(action.confirm(ticket,changed,FeedbackSyncStatus.Queued,true,true,false,true))
        }
    }
    @Test fun denialOrInvalidationCannotBeReused() {
        val action=FeedbackDeliveryAction()
        val ticket=action.begin(identity,FeedbackSyncStatus.Queued,true,true,false)!!
        assertFalse(action.confirm(ticket,identity,FeedbackSyncStatus.Queued,true,true,false,false))
        assertFalse(action.confirm(ticket,identity,FeedbackSyncStatus.Queued,true,true,false,true))
        val next=action.begin(identity,FeedbackSyncStatus.Queued,true,true,false)!!
        action.invalidate()
        assertFalse(action.confirm(next,identity,FeedbackSyncStatus.Queued,true,true,false,true))
    }
    @Test fun changedStatusCannotAuthorizeEvenWithMatchingTicket() {
        val action=FeedbackDeliveryAction()
        val ticket=action.begin(identity,FeedbackSyncStatus.Queued,true,true,false)!!
        assertFalse(action.confirm(ticket,identity,FeedbackSyncStatus.ReviewRequired,true,true,false,true))
    }
}

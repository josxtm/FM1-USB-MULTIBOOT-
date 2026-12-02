package com.josxtm.visorpr.features.feedback

import java.util.UUID
import org.junit.Assert.*
import org.junit.Test

class FeedbackReviewGateTest {
    private val identity = FeedbackReviewIdentity(UUID.randomUUID(), 1, 2,
        UUID.randomUUID(), 0, 3, 4, "main", "a".repeat(64))
    @Test fun explicitReviewIsSingleUse() {
        val gate=FeedbackReviewGate()
        val ticket=gate.begin(identity)
        assertTrue(gate.confirm(ticket,identity,true))
        assertFalse(gate.confirm(ticket,identity,true))
    }
    @Test fun declinedConsentConsumesTicket() {
        val gate=FeedbackReviewGate()
        val ticket=gate.begin(identity)
        assertFalse(gate.confirm(ticket,identity,false))
        assertFalse(gate.confirm(ticket,identity,true))
    }
    @Test fun editedNoteOrManifestCannotReuseReview() {
        for (changed in listOf(identity.copy(revision=1),identity.copy(manifestHash="b".repeat(64)))) {
            val gate=FeedbackReviewGate()
            assertFalse(gate.confirm(gate.begin(identity),changed,true))
        }
    }
    @Test fun changedSessionNoteOrDestinationCannotReuseReview() {
        for(changed in listOf(identity.copy(editorInstance=UUID.randomUUID()),identity.copy(accountId=9),
            identity.copy(repositoryId=9),identity.copy(noteId=UUID.randomUUID()),
            identity.copy(destinationRepositoryId=8),identity.copy(destinationInstallationId=8),identity.copy(destinationBranch="other"))) {
            val gate=FeedbackReviewGate()
            assertFalse(gate.confirm(gate.begin(identity),changed,true))
        }
    }
    @Test fun invalidatedOrSupersededReviewCannotAuthorize() {
        val gate=FeedbackReviewGate()
        val old=gate.begin(identity)
        val next=gate.begin(identity)
        assertFalse(gate.confirm(old,identity,true))
        assertTrue(gate.confirm(next,identity,true))
        val cancelled=gate.begin(identity)
        gate.invalidate()
        assertFalse(gate.confirm(cancelled,identity,true))
    }
    @Test fun monitoredRepositoryCannotBeDestination() {
        assertTrue(runCatching { identity.copy(destinationRepositoryId=identity.repositoryId) }.isFailure)
    }
}

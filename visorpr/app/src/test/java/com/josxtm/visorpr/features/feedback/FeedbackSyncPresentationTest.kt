package com.josxtm.visorpr.features.feedback

import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class FeedbackSyncPresentationTest {
    @Test fun onlyExactDraftWithVerifiedDestinationCanQueue() {
        assertTrue(presentFeedbackSync(FeedbackSyncStatus.Draft,true,true,false).canQueue)
        assertFalse(presentFeedbackSync(FeedbackSyncStatus.Draft,false,true,false).canQueue)
        assertFalse(presentFeedbackSync(FeedbackSyncStatus.Draft,true,false,false).canQueue)
        assertFalse(presentFeedbackSync(FeedbackSyncStatus.Draft,true,true,true).canQueue)
    }
    @Test fun unknownStateNeverEnablesQueue() {
        assertFalse(presentFeedbackSync(null,true,true,false).canQueue)
    }
    @Test fun queuedAndUncertainStatesDoNotAllowDuplicateQueueAction() {
        val statuses=listOf(FeedbackSyncStatus.Queued,FeedbackSyncStatus.Sending,
            FeedbackSyncStatus.ReviewRequired,FeedbackSyncStatus.ChangedSinceReview)
        for(state in statuses) assertFalse(presentFeedbackSync(state,true,true,false).canQueue)
    }
    @Test fun onlyReceiptStateDisplaysConfirmation() {
        val result=presentFeedbackSync(FeedbackSyncStatus.Confirmed("a".repeat(40)),true,true,false)
        assertEquals("Sincronización confirmada",result.title)
        assertTrue(result.detail.contains("a".repeat(40)))
        assertFalse(result.canQueue)
        assertFalse(presentFeedbackSync(FeedbackSyncStatus.Queued,true,true,false).title.contains("confirmada"))
    }
    @Test fun retryStatesDoNotClaimActiveTransfer() {
        val scheduled=presentFeedbackSync(FeedbackSyncStatus.RetryScheduled(Instant.EPOCH,2),true,true,false)
        assertTrue(scheduled.detail.contains("1970-01-01T00:00:00Z"))
        assertFalse(scheduled.canQueue)
        assertFalse(presentFeedbackSync(FeedbackSyncStatus.RetryAvailable(2),true,true,false).canQueue)
    }
}

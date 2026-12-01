package com.josxtm.visorpr.features.feedback

import java.io.IOException
import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class DeliveryRetryPolicyTest {
    private val now = Instant.parse("2026-12-01T22:00:00Z")
    @Test fun exponentialBackoffIsBounded() {
        listOf(30L,60L,120L,240L).forEachIndexed { index, seconds ->
            assertEquals(DeliveryRetryDecision.RetryAt(now.plusSeconds(seconds),index+1),
                DeliveryRetryPolicy.afterFailure(IOException(),index+1,now))
        }
        assertEquals(DeliveryRetryDecision.ManualReview,DeliveryRetryPolicy.afterFailure(IOException(),5,now))
    }
    @Test fun explicitRetryAfterIsHonored() {
        assertEquals(DeliveryRetryDecision.RetryAt(now.plusSeconds(600),1),
            DeliveryRetryPolicy.afterFailure(FeedbackHttpFailure(429,600),1,now))
    }
    @Test fun unsafeOrConflictingWritesRequireReview() {
        listOf(400,401,403,404,409,422).forEach { status ->
            assertEquals(DeliveryRetryDecision.ManualReview,DeliveryRetryPolicy.afterFailure(FeedbackHttpFailure(status),1,now))
        }
        assertEquals(DeliveryRetryDecision.ManualReview,DeliveryRetryPolicy.afterFailure(IllegalStateException(),1,now))
    }
    @Test fun transientServerErrorsCanRetry() {
        listOf(408,429,500,502,503,504).forEach { status ->
            assertEquals(DeliveryRetryDecision.RetryAt(now.plusSeconds(30),1),
                DeliveryRetryPolicy.afterFailure(FeedbackHttpFailure(status),1,now))
        }
    }
    @Test fun excessiveRetryAfterNeverRetriesEarly() {
        assertEquals(DeliveryRetryDecision.ManualReview,
            DeliveryRetryPolicy.afterFailure(FeedbackHttpFailure(429,Long.MAX_VALUE),1,now))
    }
}

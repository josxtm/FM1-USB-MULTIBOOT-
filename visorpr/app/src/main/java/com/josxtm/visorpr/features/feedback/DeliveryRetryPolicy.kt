package com.josxtm.visorpr.features.feedback

import java.io.IOException
import java.time.Duration
import java.time.Instant

class FeedbackHttpFailure(val status: Int, val retryAfterSeconds: Long? = null) : IOException("Feedback HTTP $status") {
    init { require(status in 400..599 && (retryAfterSeconds == null || retryAfterSeconds >= 0)) }
}
sealed interface DeliveryRetryDecision {
    data class RetryAt(val at: Instant, val failures: Int) : DeliveryRetryDecision
    data object ManualReview : DeliveryRetryDecision
}
object DeliveryRetryPolicy {
    const val MAX_ATTEMPTS = 5
    private val delaySeconds = listOf(30L, 60L, 120L, 240L)
    fun afterFailure(failure: Exception, failures: Int, now: Instant): DeliveryRetryDecision {
        require(failures > 0)
        if (failures >= MAX_ATTEMPTS) return DeliveryRetryDecision.ManualReview
        val retryable = when(failure) {
            is FeedbackHttpFailure -> failure.status == 408 || failure.status == 429 || failure.status in 500..599
            is IOException -> true
            else -> false
        }
        if (!retryable) return DeliveryRetryDecision.ManualReview
        val serverDelay = (failure as? FeedbackHttpFailure)?.retryAfterSeconds ?: 0L
        if (serverDelay > Duration.ofDays(1).seconds) return DeliveryRetryDecision.ManualReview
        return DeliveryRetryDecision.RetryAt(now.plusSeconds(maxOf(delaySeconds[failures - 1],serverDelay)), failures)
    }
}

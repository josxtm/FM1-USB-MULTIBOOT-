package com.josxtm.visorpr.features.feedback

import java.time.Instant

/** Persisted evidence for one note in one authorized destination scope.
 * No network state is inferred from a journal entry after a restart. */
data class SyncReceiptEvidence(val manifestHash:String,val commit:String) {
    init { require(manifestHash.matches(Regex("[0-9a-f]{64}")) && commit.matches(Regex("[0-9a-f]{40,64}"))) }
}
enum class SyncAttemptPhase { IN_FLIGHT, RETRY, REVIEW }
data class SyncAttemptEvidence(val manifestHash:String,val count:Int,val phase:SyncAttemptPhase,val notBefore:Instant?=null) {
    init {
        require(manifestHash.matches(Regex("[0-9a-f]{64}")) && count in 1..5)
        require((phase==SyncAttemptPhase.RETRY)==(notBefore!=null))
    }
}
sealed interface FeedbackSyncStatus {
    data object Draft:FeedbackSyncStatus
    data object Queued:FeedbackSyncStatus
    data object Sending:FeedbackSyncStatus
    data object ReviewRequired:FeedbackSyncStatus
    data object ChangedSinceReview:FeedbackSyncStatus
    data class RetryScheduled(val at:Instant,val attempts:Int):FeedbackSyncStatus
    data class RetryAvailable(val attempts:Int):FeedbackSyncStatus
    data class Confirmed(val commit:String):FeedbackSyncStatus
}

/** currentHash is the newly verified package hash, not merely a draft revision.
 * A caller may mark active only for a currently owned execution, never from disk. */
fun feedbackSyncStatus(currentHash:String?,pendingHash:String?,receipt:SyncReceiptEvidence?,
    attempt:SyncAttemptEvidence?,active:Boolean,now:Instant):FeedbackSyncStatus {
    val hashPattern=Regex("[0-9a-f]{64}")
    require(listOfNotNull(currentHash,pendingHash).all(hashPattern::matches))
    if(receipt!=null) {
        if(pendingHash!=null && pendingHash!=receipt.manifestHash ||
            attempt!=null && attempt.manifestHash!=receipt.manifestHash || active)
            return FeedbackSyncStatus.ReviewRequired
        return if(currentHash==receipt.manifestHash) FeedbackSyncStatus.Confirmed(receipt.commit)
            else FeedbackSyncStatus.ChangedSinceReview
    }
    if(pendingHash==null) return if(attempt!=null || active) FeedbackSyncStatus.ReviewRequired else FeedbackSyncStatus.Draft
    if(attempt!=null && attempt.manifestHash!=pendingHash) return FeedbackSyncStatus.ReviewRequired
    if(currentHash!=pendingHash) return FeedbackSyncStatus.ChangedSinceReview
    if(attempt==null) return if(active) FeedbackSyncStatus.ReviewRequired else FeedbackSyncStatus.Queued
    return when(attempt.phase) {
        SyncAttemptPhase.IN_FLIGHT -> if(active) FeedbackSyncStatus.Sending else FeedbackSyncStatus.ReviewRequired
        SyncAttemptPhase.REVIEW -> FeedbackSyncStatus.ReviewRequired
        SyncAttemptPhase.RETRY -> {
            if(active || attempt.count>=5) FeedbackSyncStatus.ReviewRequired
            else if(now.isBefore(checkNotNull(attempt.notBefore))) FeedbackSyncStatus.RetryScheduled(attempt.notBefore,attempt.count)
            else FeedbackSyncStatus.RetryAvailable(attempt.count)
        }
    }
}

package com.josxtm.visorpr.features.feedback

import java.util.UUID

/** A local, one-use review ticket; it is not permission to contact GitHub. */
data class FeedbackReviewIdentity(
    val editorInstance: UUID,
    val accountId: Long,
    val repositoryId: Long,
    val noteId: UUID,
    val revision: Long,
    val destinationRepositoryId: Long,
    val destinationInstallationId: Long,
    val destinationBranch: String,
    val manifestHash: String
) {
    init {
        require(accountId > 0 && repositoryId > 0 && revision >= 0)
        require(destinationRepositoryId > 0 && destinationInstallationId > 0)
        require(destinationRepositoryId != repositoryId)
        require(destinationBranch.matches(Regex("[A-Za-z0-9_-]+")))
        require(manifestHash.matches(Regex("[0-9a-f]{64}")))
    }
}

class FeedbackReviewGate {
    data class Ticket internal constructor(val id: UUID, val identity: FeedbackReviewIdentity)
    private var pending: Ticket? = null

    @Synchronized fun begin(identity: FeedbackReviewIdentity): Ticket =
        Ticket(UUID.randomUUID(), identity).also { pending = it }

    /** Consume even on failure. The UI must have displayed the exact frozen
     * manifest and attachment list, and separately obtained explicit consent. */
    @Synchronized fun confirm(ticket: Ticket, current: FeedbackReviewIdentity,
        explicitConsent: Boolean): Boolean {
        if (pending != ticket) return false
        pending = null
        return explicitConsent && ticket.identity == current
    }

    @Synchronized fun invalidate() { pending = null }
}

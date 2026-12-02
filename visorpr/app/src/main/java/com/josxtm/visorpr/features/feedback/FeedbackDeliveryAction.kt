package com.josxtm.visorpr.features.feedback

import java.util.UUID

/** A one-use UI authorization for the exact queued package and live session. */
internal data class FeedbackDeliveryIdentity(
    val editor: UUID,
    val writerVerification: UUID,
    val note: UUID,
    val manifestHash: String
) {
    init { require(manifestHash.matches(Regex("[0-9a-f]{64}"))) }
}

internal fun deliveryActionAllowed(status:FeedbackSyncStatus?,verified:Boolean,exact:Boolean,busy:Boolean):Boolean =
    verified && exact && !busy && (status==FeedbackSyncStatus.Queued || status is FeedbackSyncStatus.RetryAvailable)

internal class FeedbackDeliveryAction {
    data class Ticket internal constructor(val id:UUID,val identity:FeedbackDeliveryIdentity)
    private var pending:Ticket?=null
    @Synchronized fun begin(identity:FeedbackDeliveryIdentity,status:FeedbackSyncStatus?,verified:Boolean,exact:Boolean,busy:Boolean):Ticket? {
        pending=null
        if(!deliveryActionAllowed(status,verified,exact,busy)) return null
        return Ticket(UUID.randomUUID(),identity).also { pending=it }
    }
    @Synchronized fun confirm(ticket:Ticket,current:FeedbackDeliveryIdentity,status:FeedbackSyncStatus?,
        verified:Boolean,exact:Boolean,busy:Boolean,explicit:Boolean):Boolean {
        if(pending!=ticket) return false
        pending=null
        return explicit && ticket.identity==current && deliveryActionAllowed(status,verified,exact,busy)
    }
    @Synchronized fun invalidate() { pending=null }
}

package com.josxtm.visorpr.features.feedback

import kotlinx.coroutines.CancellationException

/** Guard checks live ownership before and after each network operation.
 * Does not undo a request already accepted by GitHub. Cancellation leaves
 * the persisted attempt in review, not eligible for blind resubmission. */
internal class GuardedFeedbackTransport(
    private val delegate:PrivateFeedbackTransport,
    private val stillAuthorized:suspend ()->Boolean
):PrivateFeedbackTransport {
    private suspend fun requireCurrent() {
        if(!stillAuthorized()) throw CancellationException("Feedback scope changed")
    }
    private suspend fun <T> guarded(operation:suspend ()->T):T {
        requireCurrent()
        val result=operation()
        requireCurrent()
        return result
    }
    override suspend fun inspect():DestinationObservation=guarded { delegate.inspect() }
    override suspend fun read(path:String):RemoteFile=guarded { delegate.read(path) }
    override suspend fun create(path:String,bytes:ByteArray) {
        guarded { delegate.create(path,bytes) }
    }
}

package com.josxtm.visorpr.features.feedback

import kotlinx.coroutines.CompletableDeferred

/**
 * One bounded request, owned by a mounted editor and used only on the main thread.
 * Mutable recording state is deliberately not Compose snapshot state: completing
 * a draw must not itself invalidate the drawing. The owner exposes the request
 * through observable state and independently guards delivery with its origin ticket.
 */
internal class CaptureFrameGate(val width: Int, val height: Int) {
    init { require(captureSizeAllowed(width, height)) }
    private val ready = CompletableDeferred<Unit>()
    private var claimed = false
    private var cancelled = false

    fun claimRecording(actualWidth: Int, actualHeight: Int): Boolean {
        if (cancelled || claimed || ready.isCompleted) return false
        if (!validFor(actualWidth, actualHeight)) {
            cancel()
            return false
        }
        claimed = true
        return true
    }

    fun finishRecording(): Boolean =
        claimed && !cancelled && ready.complete(Unit)

    fun failRecording(error: Exception) {
        cancelled = true
        ready.completeExceptionally(error)
    }

    fun validFor(actualWidth: Int, actualHeight: Int): Boolean =
        !cancelled && actualWidth == width && actualHeight == height

    suspend fun awaitRecording() = ready.await()

    fun cancel() {
        cancelled = true
        ready.cancel()
    }
}

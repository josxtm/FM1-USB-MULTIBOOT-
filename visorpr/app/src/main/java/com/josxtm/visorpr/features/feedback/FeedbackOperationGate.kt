package com.josxtm.visorpr.features.feedback

import java.util.UUID

/** Main-thread guard for asynchronous media results. The owner is the particular
 * mounted editor, not just its repository or note. */
class FeedbackOperationGate {
    enum class Kind { CAPTURE, ATTACH, PERMISSION, DICTATION }
    data class Origin(val editor: UUID, val draft: UUID, val context: String)
    data class Ticket internal constructor(val id: UUID, val kind: Kind, val origin: Origin)
    private var current: Origin? = null
    private val pending = mutableMapOf<Kind, Ticket>()

    fun update(origin: Origin?) {
        if (current != origin) {
            current = origin
            pending.clear()
        }
    }
    fun begin(kind: Kind): Ticket? {
        val origin = current ?: return null
        if (kind in pending) return null
        return Ticket(UUID.randomUUID(), kind, origin).also { pending[kind] = it }
    }
    fun finish(ticket: Ticket): Boolean {
        if (pending[ticket.kind] != ticket) return false
        pending.remove(ticket.kind)
        return current == ticket.origin
    }
    fun cancel(ticket: Ticket) {
        if (pending[ticket.kind] == ticket) pending.remove(ticket.kind)
    }
    fun invalidate() { update(null) }
}

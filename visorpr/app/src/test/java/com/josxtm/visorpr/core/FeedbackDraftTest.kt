package com.josxtm.visorpr.core

import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class FeedbackDraftTest {
    private val t = Instant.parse("2026-01-01T00:00:00Z")
    private val context = FeedbackContext("local", "repo", FeedbackScreen.RELATIONS, "node")
    @Test fun blankCannotQueue() { assertFalse(FeedbackDraft.create(context,"dev",t).canQueue) }
    @Test fun textEditPreservesIdentityAndContext() {
        val original = FeedbackDraft.create(context,"dev",t)
        val changed = original.edit("Texto de prueba",t.plusSeconds(1))
        assertEquals(original.id,changed.id)
        assertEquals(context,changed.context)
        assertEquals(1L,changed.revision)
        assertTrue(changed.canQueue)
    }
    @Test fun identicalEditDoesNotAdvanceRevision() {
        val d = FeedbackDraft.create(context,"dev",t)
        assertEquals(d,d.edit("",t.plusSeconds(1)))
    }
    @Test(expected = IllegalArgumentException::class) fun oldTimestampRejected() {
        FeedbackDraft.create(context,"dev",t).edit("x",t.minusSeconds(1))
    }
}

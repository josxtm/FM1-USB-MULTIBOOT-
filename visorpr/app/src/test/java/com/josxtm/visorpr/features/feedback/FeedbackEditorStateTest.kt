package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.*
import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class FeedbackEditorStateTest {
    private val t = Instant.parse("2026-01-01T00:00:00Z")
    private val draft = FeedbackDraft.create(FeedbackContext("a","r",FeedbackScreen.AGENDA),"dev",t)
    private val state = FeedbackEditorState(draft,DraftSaveState.SAVED_LOCAL)
    @Test fun oldWriteDoesNotMarkNewTextSaved() {
        val next = state.edit("one",t).edit("two",t)
        assertEquals(next,next.saved(draft.id,1,true))
        assertEquals(DraftSaveState.SAVING,next.saveState)
    }
    @Test fun confirmedRevisionUpdatesState() {
        val next = state.edit("one",t)
        assertEquals(DraftSaveState.SAVED_LOCAL,next.saved(draft.id,1,true).saveState)
    }
    @Test fun failedWritePreservesDraft() {
        val next = state.edit("one",t)
        val failed = next.saved(draft.id,1,false)
        assertEquals("one",failed.draft!!.text)
        assertEquals(DraftSaveState.ERROR,failed.saveState)
    }
    @Test fun clockRollbackDoesNotLoseInput() {
        val next = state.edit("one",t.minusSeconds(1))
        assertEquals("one",next.draft!!.text)
        assertEquals(t,next.draft.updatedAt)
    }
    @Test fun unrelatedDraftCannotChangeStatus() {
        val next = state.edit("one",t)
        assertEquals(next,next.saved(java.util.UUID.randomUUID(),1,true))
    }
}

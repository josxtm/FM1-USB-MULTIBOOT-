package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.FeedbackDraft
import java.time.Instant

enum class DraftSaveState { LOADING, SAVING, SAVED_LOCAL, ERROR }
data class FeedbackEditorState(
    val draft: FeedbackDraft? = null,
    val saveState: DraftSaveState = DraftSaveState.LOADING
) {
    fun edit(text: String, clock: Instant): FeedbackEditorState {
        val old = draft ?: return this
        // Wall-clock corrections must not block editing.
        val next = old.edit(text, maxOf(clock, old.updatedAt))
        return if (next == old) this else copy(draft = next, saveState = DraftSaveState.SAVING)
    }
    fun saved(id: java.util.UUID, revision: Long, ok: Boolean): FeedbackEditorState =
        if (draft?.id != id || draft.revision != revision) this
        else copy(saveState = if (ok) DraftSaveState.SAVED_LOCAL else DraftSaveState.ERROR)
}

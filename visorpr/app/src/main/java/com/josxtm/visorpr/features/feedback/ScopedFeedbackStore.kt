package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.FeedbackDraft
import com.josxtm.visorpr.core.FeedbackContext
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import com.josxtm.visorpr.core.data.FeedbackDao
import com.josxtm.visorpr.core.data.FeedbackDraftRow
import java.util.UUID
import java.time.Instant

// Scope is immutable. No global lastDraft, no reads by UUID without checking ownership.
// This is the data boundary, not the authorization boundary: callers must obtain
// a verified workspace from the current authenticated session.
class ScopedFeedbackStore(private val dao:FeedbackDao,val workspace:RepositoryWorkspace) {
    suspend fun list():List<FeedbackDraft> =
        dao.list(workspace.accountKey,workspace.repositoryKey).map { row ->
            row.toDomain().also { check(workspace.owns(it.context)) }
        }.sortedByDescending { it.updatedAt }
    suspend fun read(id:UUID):FeedbackDraft? =
        dao.read(id.toString())?.toDomain()?.takeIf { workspace.owns(it.context) }
    suspend fun save(draft:FeedbackDraft):Boolean {
        require(workspace.owns(draft.context)) { "Feedback workspace mismatch" }
        return dao.save(FeedbackDraftRow.from(draft))
    }
    suspend fun create(context:FeedbackContext,version:String,at:Instant=Instant.now()):FeedbackDraft {
        require(workspace.owns(context))
        val draft=FeedbackDraft.create(context,version,at)
        check(save(draft))
        return draft
    }
}

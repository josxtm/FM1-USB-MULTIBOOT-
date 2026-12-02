package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.*
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import java.time.Instant
import java.util.UUID
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class FeedbackLocalStageTest {
    @get:Rule val folder=TemporaryFolder()
    private val workspace=RepositoryWorkspace(1,2)
    private val lease=EditorLease(workspace,UUID.randomUUID())
    private val binding=FeedbackAppBinding(ApprovedFeedbackDestination(3,4,"main"),1,5,6)
    private val now=Instant.EPOCH
    private val draft=FeedbackDraft.create(workspace.feedback(FeedbackScreen.AGENDA),"fixture",now)
    private val bundle=FeedbackBundle(draft.id,emptyList(),DeliveryFile("notes/${draft.id}.json","fixture".toByteArray()))
    @Test fun exactConsentStagesAndPersistsWithoutTransfer() {
        val root=folder.newFolder()
        val queue=ReviewedFeedbackQueue(root,workspace,binding)
        assertTrue(queue.stageReviewed(lease,draft,bundle,bundle.manifest.hash,true,now))
        assertEquals(FeedbackSyncStatus.Queued,ReviewedFeedbackQueue(root,workspace,binding).status(draft.id,bundle.manifest.hash,now))
        assertFalse(queue.stageReviewed(lease,draft,bundle,bundle.manifest.hash,true,now))
    }
    @Test fun mismatchAndDeclineNeverStage() {
        val queue=ReviewedFeedbackQueue(folder.newFolder(),workspace,binding)
        assertFalse(queue.stageReviewed(lease,draft,bundle,"a".repeat(64),true,now))
        assertFalse(queue.stageReviewed(lease,draft,bundle,bundle.manifest.hash,false,now))
        assertTrue(queue.pending().isEmpty())
    }
    @Test fun wrongWorkspaceFailsClosed() {
        val queue=ReviewedFeedbackQueue(folder.newFolder(),workspace,binding)
        assertTrue(runCatching { queue.stageReviewed(EditorLease(RepositoryWorkspace(1,9),UUID.randomUUID()),draft,bundle,bundle.manifest.hash,true,now) }.isFailure)
        assertTrue(queue.pending().isEmpty())
    }
}

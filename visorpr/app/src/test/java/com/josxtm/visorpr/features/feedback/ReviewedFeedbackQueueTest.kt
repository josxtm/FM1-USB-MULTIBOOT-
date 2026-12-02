package com.josxtm.visorpr.features.feedback

import java.util.UUID
import java.time.Instant
import com.josxtm.visorpr.core.*
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class ReviewedFeedbackQueueTest {
    @get:Rule val folder=TemporaryFolder()
    private val workspace=RepositoryWorkspace(1,2)
    private val lease=EditorLease(workspace,UUID.randomUUID())
    private val binding=FeedbackAppBinding(ApprovedFeedbackDestination(3,4,"main"),1,5,6)
    private val build=FeedbackBuild(2,"a".repeat(40))
    private val at=Instant.parse("2026-12-01T22:00:00Z")
    private val draft=FeedbackDraft.create(workspace.feedback(FeedbackScreen.AGENDA,"PR #7"),"fixture",at).edit("test",at)
    private val consent=FeedbackConsent(true,true,true)
    private fun file(text:String):ManifestAttachment {
        val bytes=text.toByteArray()
        return ManifestAttachment(DeliveryFile("attachments/${draft.id}/${sha256(bytes)}.txt",bytes),"text/plain")
    }
    @Test fun onlyExplicitMatchingReviewStagesImmutableBundle() {
        val root=folder.newFolder()
        val queue=ReviewedFeedbackQueue(root,workspace,binding)
        val files=listOf(file("example"))
        val preview=queue.prepare(lease,draft,build,consent,files,"owner/repo")
        assertTrue(queue.pending().isEmpty())
        assertTrue(queue.confirm(preview.ticket,lease,draft,build,consent,files,true,"owner/repo"))
        assertFalse(queue.confirm(preview.ticket,lease,draft,build,consent,files,true,"owner/repo"))
        val stored=ReviewedFeedbackQueue(root,workspace,binding).read(draft.id)!!
        assertEquals(preview.bundle.manifest.hash,stored.manifest.hash)
        assertEquals(preview.bundle.attachments.single().hash,stored.attachments.single().hash)
    }
    @Test fun changedTextAttachmentsOrConsentDoNotStage() {
        val queue=ReviewedFeedbackQueue(folder.newFolder(),workspace,binding)
        val files=listOf(file("example"))
        val a=queue.prepare(lease,draft,build,consent,files)
        assertFalse(queue.confirm(a.ticket,lease,draft.edit("changed",at),build,consent,files,true))
        val b=queue.prepare(lease,draft,build,consent,files)
        assertFalse(queue.confirm(b.ticket,lease,draft,build,consent,listOf(file("changed")),true))
        val c=queue.prepare(lease,draft,build,consent,files)
        assertFalse(queue.confirm(c.ticket,lease,draft,build,consent,files,false))
        assertTrue(queue.pending().isEmpty())
    }
    @Test fun differentDestinationAndWorkspaceDoNotExposeQueue() {
        val root=folder.newFolder()
        val queue=ReviewedFeedbackQueue(root,workspace,binding)
        val preview=queue.prepare(lease,draft,build,FeedbackConsent(true),emptyList())
        assertTrue(queue.confirm(preview.ticket,lease,draft,build,FeedbackConsent(true),emptyList(),true))
        assertTrue(ReviewedFeedbackQueue(root,workspace,binding.copy(destination=binding.destination.copy(repositoryId=7))).pending().isEmpty())
        assertTrue(ReviewedFeedbackQueue(root,RepositoryWorkspace(1,8),binding).pending().isEmpty())
        assertTrue(runCatching { ReviewedFeedbackQueue(root,RepositoryWorkspace(9,8),binding) }.isFailure)
    }
    @Test fun excessiveTextCannotBeReviewedOrStaged() {
        val queue=ReviewedFeedbackQueue(folder.newFolder(),workspace,binding)
        val oversized=draft.edit("a".repeat(65537),at)
        assertTrue(runCatching { queue.prepare(lease,oversized,build,consent,emptyList()) }.isFailure)
        assertTrue(queue.pending().isEmpty())
    }
    @Test fun changedEditorInstanceInvalidatesReview() {
        val queue=ReviewedFeedbackQueue(folder.newFolder(),workspace,binding)
        val preview=queue.prepare(lease,draft,build,consent,emptyList())
        assertFalse(queue.confirm(preview.ticket,lease.copy(instance=UUID.randomUUID()),draft,build,consent,emptyList(),true))
        assertTrue(queue.pending().isEmpty())
    }
}

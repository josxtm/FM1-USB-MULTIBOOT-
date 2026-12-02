package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.*
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import java.time.Instant
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class FeedbackManualDeliveryTest {
    @get:Rule val folder=TemporaryFolder()
    private val workspace=RepositoryWorkspace(1,2)
    private val lease=EditorLease(workspace,UUID.randomUUID())
    private val binding=FeedbackAppBinding(ApprovedFeedbackDestination(3,4,"main"),1,5,6)
    private val now=Instant.EPOCH
    private val draft=FeedbackDraft.create(workspace.feedback(FeedbackScreen.AGENDA),"fixture",now)
    private val media="attachment".toByteArray()
    private val bundle=FeedbackBundle(draft.id,listOf(DeliveryFile("attachments/${draft.id}/${sha256(media)}.txt",media)),
        DeliveryFile("notes/${draft.id}.json","fixture".toByteArray()))
    private val hash=bundle.manifest.hash
    private class Remote:PrivateFeedbackTransport {
        var calls=0
        var visibility="private"
        var afterCreate:()->Unit={}
        val stored=linkedMapOf<String,ByteArray>()
        val writes=mutableListOf<String>()
        override suspend fun inspect():DestinationObservation {
            calls++;return DestinationObservation(3,4,"main",visibility,true)
        }
        override suspend fun read(path:String):RemoteFile {
            calls++;return stored[path]?.let { RemoteFile.Present(sha256(it),"c".repeat(40)) } ?: RemoteFile.Missing
        }
        override suspend fun create(path:String,bytes:ByteArray) {
            calls++;check(!stored.containsKey(path));stored[path]=bytes.copyOf();writes+=path;afterCreate()
        }
    }
    @Test fun stagedPackageDeliveredManifestLastAndReceiptPreventsDuplicate()=runBlocking {
        val root=folder.newFolder()
        val queue=ReviewedFeedbackQueue(root,workspace,binding)
        val remote=Remote()
        assertTrue(queue.stageReviewed(lease,draft,bundle,hash,true,now))
        assertEquals(FeedbackSyncStatus.Confirmed("c".repeat(40)),queue.attemptReviewed(draft.id,hash,remote){now})
        assertEquals(listOf(bundle.attachments.single().path,bundle.manifest.path),remote.writes)
        val calls=remote.calls
        assertEquals(FeedbackSyncStatus.Confirmed("c".repeat(40)),ReviewedFeedbackQueue(root,workspace,binding)
            .attemptReviewed(draft.id,hash,remote){now})
        assertEquals(calls,remote.calls)
    }
    @Test fun wrongHashOrMissingConsentNeverContactsRemote()=runBlocking {
        val queue=ReviewedFeedbackQueue(folder.newFolder(),workspace,binding)
        val remote=Remote()
        assertEquals(FeedbackSyncStatus.Draft,queue.attemptReviewed(draft.id,hash,remote){now})
        assertTrue(queue.stageReviewed(lease,draft,bundle,hash,true,now))
        assertEquals(FeedbackSyncStatus.ChangedSinceReview,queue.attemptReviewed(draft.id,"a".repeat(64),remote){now})
        assertEquals(0,remote.calls)
    }
    @Test fun publicDestinationNeverWrites()=runBlocking {
        val queue=ReviewedFeedbackQueue(folder.newFolder(),workspace,binding)
        val remote=Remote().apply { visibility="public" }
        assertTrue(queue.stageReviewed(lease,draft,bundle,hash,true,now))
        assertEquals(FeedbackSyncStatus.ReviewRequired,queue.attemptReviewed(draft.id,hash,remote){now})
        assertTrue(remote.writes.isEmpty())
    }
    @Test fun cancellationAfterFirstWriteRequiresReviewAndNeverResumesBlindly()=runBlocking {
        val root=folder.newFolder()
        val queue=ReviewedFeedbackQueue(root,workspace,binding)
        val remote=Remote()
        var valid=true
        remote.afterCreate={valid=false}
        assertTrue(queue.stageReviewed(lease,draft,bundle,hash,true,now))
        assertTrue(runCatching { queue.attemptReviewed(draft.id,hash,GuardedFeedbackTransport(remote){valid}){now} }
            .exceptionOrNull() is CancellationException)
        assertEquals(listOf(bundle.attachments.single().path),remote.writes)
        val calls=remote.calls
        assertEquals(FeedbackSyncStatus.ReviewRequired,ReviewedFeedbackQueue(root,workspace,binding)
            .attemptReviewed(draft.id,hash,remote){now})
        assertEquals(calls,remote.calls)
    }
}

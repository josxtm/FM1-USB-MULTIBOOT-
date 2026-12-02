package com.josxtm.visorpr.features.feedback

import java.io.File
import java.time.Instant
import java.util.UUID
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class FeedbackReceiptRecoveryTest {
    @get:Rule val folder=TemporaryFolder()
    private val approved=ApprovedFeedbackDestination(3,4,"main")
    private val binding=FeedbackAppBinding(approved,1,5,6)
    private val workspace=RepositoryWorkspace(1,2)
    private val id=UUID.randomUUID()
    private val bundle=FeedbackBundle(id,emptyList(),DeliveryFile("notes/$id.json","fixture".toByteArray()))
    private val receipt=DeliveryReceipt(id,"a".repeat(40),bundle.manifest.hash)
    private val now=Instant.parse("2026-12-02T00:00:00Z")
    private class NoNetwork:PrivateFeedbackTransport {
        var calls=0
        override suspend fun inspect():DestinationObservation { calls++;error("Unexpected network") }
        override suspend fun read(path:String):RemoteFile { calls++;error("Unexpected network") }
        override suspend fun create(path:String,bytes:ByteArray) { calls++;error("Unexpected network") }
    }
    private fun journalRecord(destination:ApprovedFeedbackDestination=approved)=
        DeliveryAttempt(destination,bundle.manifest.hash,1,AttemptPhase.IN_FLIGHT)
    private fun writeReceipt(root:File,proof:DeliveryReceipt=receipt) {
        File(root,"$id.receipt").writeText("${proof.noteId}\n${proof.manifestHash}\n${proof.manifestCommit}\n")
    }
    @Test fun interruptedCleanupReusesReceiptWithoutNetwork()=runBlocking {
        val dir=folder.newFolder()
        val outbox=LocalOutbox(dir)
        val journal=DeliveryAttemptJournal(folder.newFolder())
        outbox.stage(bundle)
        journal.write(id,journalRecord())
        writeReceipt(dir)
        val remote=NoNetwork()
        val controller=OutboxDeliveryController(outbox,journal,approved,remote){now}
        assertEquals(OutboxDeliveryResult.Confirmed(receipt),controller.attempt(id))
        assertEquals(OutboxDeliveryResult.Confirmed(receipt),controller.attempt(id))
        assertTrue(outbox.pending().isEmpty())
        assertEquals(0,remote.calls)
    }
    @Test fun mismatchedReceiptOrDestinationCannotRecover()=runBlocking {
        val dir=folder.newFolder()
        val outbox=LocalOutbox(dir)
        val journal=DeliveryAttemptJournal(folder.newFolder())
        outbox.stage(bundle)
        journal.write(id,journalRecord())
        writeReceipt(dir,receipt.copy(manifestHash="b".repeat(64)))
        val remote=NoNetwork()
        val controller=OutboxDeliveryController(outbox,journal,approved,remote){now}
        assertEquals(OutboxDeliveryResult.ReviewRequired,controller.attempt(id))
        writeReceipt(dir)
        journal.write(id,journalRecord(approved.copy(repositoryId=8)))
        assertEquals(OutboxDeliveryResult.ReviewRequired,controller.attempt(id))
        assertEquals(1,outbox.pending().size)
        assertEquals(0,remote.calls)
    }
    @Test fun scopedStatusUsesActualPersistedEvidence() {
        val root=folder.newFolder()
        val scope=File(root,"reviewed/1/2/5/3/4/main")
        val dir=File(scope,"outbox")
        val outbox=LocalOutbox(dir)
        val journal=DeliveryAttemptJournal(File(scope,"attempts"))
        val queue=ReviewedFeedbackQueue(root,workspace,binding)
        assertEquals(FeedbackSyncStatus.Draft,queue.status(id,bundle.manifest.hash,now))
        outbox.stage(bundle)
        assertEquals(FeedbackSyncStatus.Queued,queue.status(id,bundle.manifest.hash,now))
        journal.write(id,journalRecord())
        assertEquals(FeedbackSyncStatus.ReviewRequired,queue.status(id,bundle.manifest.hash,now))
        outbox.acknowledge(receipt)
        assertEquals(FeedbackSyncStatus.Confirmed(receipt.manifestCommit),queue.status(id,bundle.manifest.hash,now))
        assertEquals(FeedbackSyncStatus.ChangedSinceReview,queue.status(id,"b".repeat(64),now))
        assertEquals(FeedbackSyncStatus.Draft,ReviewedFeedbackQueue(root,RepositoryWorkspace(1,9),binding).status(id,bundle.manifest.hash,now))
    }
    @Test fun corruptOrOrphanReceiptRequiresReview() {
        val root=folder.newFolder()
        val dir=File(root,"reviewed/1/2/5/3/4/main/outbox")
        assertTrue(dir.mkdirs())
        val queue=ReviewedFeedbackQueue(root,workspace,binding)
        File(dir,"$id.receipt").writeText("invalid")
        assertEquals(FeedbackSyncStatus.ReviewRequired,queue.status(id,bundle.manifest.hash,now))
        writeReceipt(dir)
        assertEquals(FeedbackSyncStatus.ReviewRequired,queue.status(id,bundle.manifest.hash,now))
    }
}

package com.josxtm.visorpr.features.feedback

import java.io.File
import java.time.Instant
import java.util.UUID
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.CancellationException
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class OutboxDeliveryControllerTest {
    @get:Rule val folder=TemporaryFolder()
    private val approved=ApprovedFeedbackDestination(10,20,"main")
    private val note=UUID.randomUUID()
    private val bundle=FeedbackBundle(note,emptyList(),DeliveryFile("notes/$note.json","fixture".toByteArray()))
    private var now=Instant.parse("2026-12-01T22:00:00Z")
    private class Remote:PrivateFeedbackTransport {
        var inspections=0
        var writes=0
        var failure:Exception?=null
        var visibility="private"
        var remote:RemoteFile=RemoteFile.Missing
        override suspend fun inspect():DestinationObservation {
            inspections++
            failure?.let { throw it }
            return DestinationObservation(10,20,"main",visibility,true)
        }
        override suspend fun read(path:String)=remote
        override suspend fun create(path:String,bytes:ByteArray) {
            writes++
            remote=RemoteFile.Present(sha256(bytes),"a".repeat(40))
        }
    }
    @Test fun retrySurvivesControllerRecreationAndHonorsDeadline()=runBlocking {
        val out=LocalOutbox(folder.newFolder("queue"))
        val journalDir=folder.newFolder("attempts")
        val remote=Remote().apply { failure=FeedbackHttpFailure(429,600) }
        out.stage(bundle)
        fun controller()=OutboxDeliveryController(out,DeliveryAttemptJournal(journalDir),approved,remote){now}
        assertEquals(OutboxDeliveryResult.Waiting(now.plusSeconds(600)),controller().attempt(note))
        assertEquals(OutboxDeliveryResult.Waiting(now.plusSeconds(600)),controller().attempt(note))
        assertEquals(1,remote.inspections)
        now=now.plusSeconds(600)
        remote.failure=null
        assertTrue(controller().attempt(note) is OutboxDeliveryResult.Confirmed)
        assertEquals(1,remote.writes)
        assertTrue(out.pending().isEmpty())
    }
    @Test fun publicDestinationNeverWritesAndNeedsReview()=runBlocking {
        val out=LocalOutbox(folder.newFolder("queue"))
        val journal=DeliveryAttemptJournal(folder.newFolder("attempts"))
        val remote=Remote().apply { visibility="public" }
        out.stage(bundle)
        val controller=OutboxDeliveryController(out,journal,approved,remote){now}
        assertEquals(OutboxDeliveryResult.ReviewRequired,controller.attempt(note))
        assertEquals(AttemptPhase.REVIEW,journal.read(note)?.phase)
        assertEquals(0,remote.writes)
        assertEquals(listOf(note),out.pending())
    }
    @Test fun cancelledAttemptIsNotAutomaticallyReplayed()=runBlocking {
        val out=LocalOutbox(folder.newFolder("queue"))
        val journal=DeliveryAttemptJournal(folder.newFolder("attempts"))
        val remote=Remote().apply { failure=CancellationException("fixture") }
        out.stage(bundle)
        val controller=OutboxDeliveryController(out,journal,approved,remote){now}
        assertTrue(runCatching { controller.attempt(note) }.exceptionOrNull() is CancellationException)
        assertEquals(AttemptPhase.IN_FLIGHT,journal.read(note)?.phase)
        remote.failure=null
        assertEquals(OutboxDeliveryResult.ReviewRequired,controller.attempt(note))
        assertEquals(1,remote.inspections)
        assertEquals(0,remote.writes)
    }
    @Test fun destinationCannotChangeAfterAttempt()=runBlocking {
        val out=LocalOutbox(folder.newFolder("queue"))
        val journal=DeliveryAttemptJournal(folder.newFolder("attempts"))
        val remote=Remote().apply { failure=FeedbackHttpFailure(503) }
        out.stage(bundle)
        OutboxDeliveryController(out,journal,approved,remote){now}.attempt(note)
        now=now.plusSeconds(60)
        remote.failure=null
        val other=OutboxDeliveryController(out,journal,approved.copy(repositoryId=11),remote){now}
        assertEquals(OutboxDeliveryResult.ReviewRequired,other.attempt(note))
        assertEquals(1,remote.inspections)
        assertEquals(0,remote.writes)
    }
    @Test fun fiveAttemptsThenStops()=runBlocking {
        val out=LocalOutbox(folder.newFolder("queue"))
        val journal=DeliveryAttemptJournal(folder.newFolder("attempts"))
        val remote=Remote().apply { failure=FeedbackHttpFailure(503) }
        out.stage(bundle)
        val controller=OutboxDeliveryController(out,journal,approved,remote){now}
        repeat(4) {
            assertTrue(controller.attempt(note) is OutboxDeliveryResult.Waiting)
            now=now.plusSeconds(300)
        }
        assertEquals(OutboxDeliveryResult.ReviewRequired,controller.attempt(note))
        assertEquals(5,journal.read(note)?.count)
        assertEquals(OutboxDeliveryResult.ReviewRequired,controller.attempt(note))
        assertEquals(5,remote.inspections)
        assertEquals(0,remote.writes)
    }
}

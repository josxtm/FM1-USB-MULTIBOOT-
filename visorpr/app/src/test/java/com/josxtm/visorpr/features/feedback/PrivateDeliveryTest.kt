package com.josxtm.visorpr.features.feedback

import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test
import java.util.UUID

class PrivateDeliveryTest {
    private val target = ApprovedFeedbackDestination(123,456,"main")
    private val id = UUID.fromString("12345678-0000-0000-0000-000000000001")
    private val data = "fixture".toByteArray()
    private val item = DeliveryFile("attachments/$id/${sha256(data)}.txt",data)
    private val note = DeliveryFile("notes/$id.json","fixture manifest".toByteArray())
    private val bundle = FeedbackBundle(id,listOf(item),note)
    private class Fake : PrivateFeedbackTransport {
        var observation = DestinationObservation(123,456,"main","private",true)
        val files = mutableMapOf<String,RemoteFile.Present>()
        val writes = mutableListOf<String>()
        var failAfterWrite = false
        override suspend fun inspect() = observation
        override suspend fun read(path: String): RemoteFile = files[path] ?: RemoteFile.Missing
        override suspend fun create(path: String, bytes: ByteArray) {
            check(path !in files)
            writes.add(path)
            files[path] = RemoteFile.Present(sha256(bytes),"a".repeat(40))
            if (failAfterWrite) error("Uncertain write")
        }
    }
    @Test fun publicDestinationNeverWritten() = runBlocking {
        val fake = Fake().apply { observation = observation.copy(visibility = "public") }
        assertTrue(runCatching { PrivateFeedbackDelivery(target,fake).deliver(bundle) }.isFailure)
        assertTrue(fake.writes.isEmpty())
    }
    @Test fun wrongRepositoryNeverWritten() = runBlocking {
        val fake = Fake().apply { observation = observation.copy(repositoryId = 999) }
        assertTrue(runCatching { PrivateFeedbackDelivery(target,fake).deliver(bundle) }.isFailure)
        assertTrue(fake.writes.isEmpty())
    }
    @Test fun attachmentsBeforeManifestAndIdempotent() = runBlocking {
        val fake = Fake()
        val engine = PrivateFeedbackDelivery(target,fake)
        assertEquals(id,engine.deliver(bundle).noteId)
        assertEquals(listOf(item.path,note.path),fake.writes)
        assertEquals(note.hash,engine.deliver(bundle).manifestHash)
        assertEquals(2,fake.writes.size)
    }
    @Test fun conflictingManifestStopsBeforeAttachments() = runBlocking {
        val fake = Fake().apply { files[note.path] = RemoteFile.Present("b".repeat(64),"a".repeat(40)) }
        assertTrue(runCatching { PrivateFeedbackDelivery(target,fake).deliver(bundle) }.exceptionOrNull() is FeedbackConflict)
        assertTrue(fake.writes.isEmpty())
    }
    @Test fun ambiguousWriteReconciledWithoutDuplicate() = runBlocking {
        val fake = Fake().apply { failAfterWrite = true }
        val engine = PrivateFeedbackDelivery(target,fake)
        assertTrue(runCatching { engine.deliver(bundle) }.isFailure)
        fake.failAfterWrite = false
        engine.deliver(bundle)
        assertEquals(listOf(item.path,note.path),fake.writes)
    }
    @Test fun noReceiptWhenPublishedAttachmentMissing() = runBlocking {
        val fake = Fake().apply { files[note.path] = RemoteFile.Present(note.hash,"a".repeat(40)) }
        assertTrue(runCatching { PrivateFeedbackDelivery(target,fake).deliver(bundle) }.isFailure)
        assertTrue(fake.writes.isEmpty())
    }
}

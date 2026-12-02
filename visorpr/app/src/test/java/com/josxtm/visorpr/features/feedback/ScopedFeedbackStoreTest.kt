package com.josxtm.visorpr.features.feedback

import androidx.room.Room
import org.robolectric.RuntimeEnvironment
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.junit.runner.RunWith
import org.junit.Assert.*
import org.junit.Before
import org.junit.After
import org.junit.Test
import kotlinx.coroutines.runBlocking
import com.josxtm.visorpr.core.*
import com.josxtm.visorpr.core.data.LocalDatabase
import com.josxtm.visorpr.core.github.RepositoryWorkspace

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class ScopedFeedbackStoreTest {
    private lateinit var db:LocalDatabase
    private val a=RepositoryWorkspace(10,20)
    private val b=RepositoryWorkspace(11,20)
    private val c=RepositoryWorkspace(10,21)
    @Before fun init() {
        db=Room.inMemoryDatabaseBuilder(RuntimeEnvironment.getApplication(),LocalDatabase::class.java)
            .allowMainThreadQueries().build()
    }
    @After fun close() { db.close() }
    @Test fun notesRemainSeparateByAccountAndRepository()=runBlocking {
        val first=ScopedFeedbackStore(db.feedback(),a)
        val second=ScopedFeedbackStore(db.feedback(),b)
        val third=ScopedFeedbackStore(db.feedback(),c)
        val note=first.create(a.feedback(FeedbackScreen.AGENDA),"fixture")
        second.create(b.feedback(FeedbackScreen.AGENDA),"fixture")
        third.create(c.feedback(FeedbackScreen.RELATIONS),"fixture")
        assertEquals(listOf(note.id),first.list().map { it.id })
        assertNull(second.read(note.id))
        assertNull(third.read(note.id))
        assertEquals(1,second.list().size)
        assertEquals(1,third.list().size)
    }
    @Test fun foreignDraftCannotBeSaved()=runBlocking {
        val first=ScopedFeedbackStore(db.feedback(),a)
        val note=first.create(a.feedback(FeedbackScreen.AGENDA),"fixture")
        val second=ScopedFeedbackStore(db.feedback(),b)
        assertTrue(runCatching { second.save(note) }.isFailure)
        assertTrue(second.list().isEmpty())
        assertEquals(note,first.read(note.id))
    }
    @Test fun mediaCannotBeReadOrWrittenByOtherWorkspace()=runBlocking {
        val context=RuntimeEnvironment.getApplication()
        val note=ScopedFeedbackStore(db.feedback(),a).create(a.feedback(FeedbackScreen.AGENDA),"fixture")
        val own=ScopedAttachments(context,db.feedback(),a)
        val items=own.addBytes(note.id,"text/plain","fixture".toByteArray())
        val key=items.single().key
        for(other in listOf(b,c)) {
            val foreign=ScopedAttachments(context,db.feedback(),other)
            assertTrue(runCatching { foreign.list(note.id) }.isFailure)
            assertTrue(runCatching { foreign.addBytes(note.id,"text/plain","bad".toByteArray()) }.isFailure)
            assertTrue(runCatching { foreign.remove(note.id,key) }.isFailure)
            assertTrue(runCatching { foreign.preview(note.id,key) }.isFailure)
        }
        assertEquals(items,own.list(note.id))
        assertTrue(LocalAttachments(context).list(note.id).isEmpty())
        assertTrue(own.remove(note.id,key).isEmpty())
    }
    @Test fun mediaIsIndependentAcrossNotesAndRecoveredInstances()=runBlocking {
        val context=RuntimeEnvironment.getApplication()
        val store=ScopedFeedbackStore(db.feedback(),a)
        val first=store.create(a.feedback(FeedbackScreen.AGENDA),"fixture")
        val second=store.create(a.feedback(FeedbackScreen.RELATIONS),"fixture")
        val own=ScopedAttachments(context,db.feedback(),a)
        val items=own.addBytes(first.id,"text/plain","persisted".toByteArray())
        assertEquals(items,ScopedAttachments(context,db.feedback(),a).list(first.id))
        assertTrue(own.list(second.id).isEmpty())
        assertEquals(items,own.addBytes(first.id,"text/plain","persisted".toByteArray()))
        assertTrue(own.remove(first.id,items.single().key).isEmpty())
    }
    @Test fun mediaRequiresPersistedNote()=runBlocking {
        val own=ScopedAttachments(RuntimeEnvironment.getApplication(),db.feedback(),a)
        val missing=java.util.UUID.randomUUID()
        assertTrue(runCatching { own.addBytes(missing,"text/plain","fixture".toByteArray()) }.isFailure)
        assertTrue(runCatching { own.list(missing) }.isFailure)
    }
    @Test fun reviewReturnsOnlySelectedOwnedBytes()=runBlocking {
        val context=RuntimeEnvironment.getApplication()
        val note=ScopedFeedbackStore(db.feedback(),a).create(a.feedback(FeedbackScreen.AGENDA),"fixture")
        val own=ScopedAttachments(context,db.feedback(),a)
        val first="selected".toByteArray()
        val key=own.addBytes(note.id,"text/plain",first).single().key
        own.addBytes(note.id,"text/plain","excluded".toByteArray())
        val result=own.reviewFiles(note.id,setOf(key))
        assertEquals(1,result.size)
        assertArrayEquals(first,result.single().file.bytes())
        assertEquals("attachments/${note.id}/$key",result.single().file.path)
        assertTrue(own.reviewFiles(note.id,emptySet()).isEmpty())
        assertTrue(runCatching { ScopedAttachments(context,db.feedback(),b).reviewFiles(note.id,setOf(key)) }.isFailure)
    }
    @Test fun reviewRejectsMissingOversizedOrAlteredBytes()=runBlocking {
        val context=RuntimeEnvironment.getApplication()
        val note=ScopedFeedbackStore(db.feedback(),a).create(a.feedback(FeedbackScreen.AGENDA),"fixture")
        val own=ScopedAttachments(context,db.feedback(),a)
        val item=own.addBytes(note.id,"text/plain","original".toByteArray()).single()
        val file=java.io.File(context.filesDir,"feedback-scoped/${a.accountId}/${a.repositoryId}/${note.id}/${item.key}")
        file.writeText("modified")
        assertTrue(runCatching { own.reviewFiles(note.id,setOf(item.key)) }.isFailure)
        assertTrue(runCatching { own.reviewFiles(note.id,setOf("a".repeat(64)+".txt")) }.isFailure)
        val large=own.addBytes(note.id,"text/plain",ByteArray(FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES+1){65})
            .single { it.bytes>FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES }
        assertTrue(runCatching { own.reviewFiles(note.id,setOf(large.key)) }.isFailure)
    }
    @Test fun recoveredStoreKeepsOriginalContextAndText()=runBlocking {
        val first=ScopedFeedbackStore(db.feedback(),a)
        val note=first.create(a.feedback(FeedbackScreen.RELATIONS,"PR #5"),"fixture")
        val edited=note.edit("prueba",note.updatedAt)
        assertTrue(first.save(edited))
        val recovered=ScopedFeedbackStore(db.feedback(),a)
        assertEquals(edited,recovered.read(note.id))
        assertEquals(listOf(edited),recovered.list())
    }
}

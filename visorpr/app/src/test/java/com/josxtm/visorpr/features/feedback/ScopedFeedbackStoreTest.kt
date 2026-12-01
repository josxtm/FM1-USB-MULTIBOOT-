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

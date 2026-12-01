package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.*
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import org.junit.Assert.*
import org.junit.Test
import java.time.Instant

class DraftWriteBufferTest {
    private val now=Instant.parse("2026-01-01T00:00:00Z")
    private val a=RepositoryWorkspace(1,2)
    private val b=RepositoryWorkspace(3,2)
    @Test fun coalescesOnlySameUuid() {
        val first=FeedbackDraft.create(a.feedback(FeedbackScreen.AGENDA),"fixture",now)
        val second=FeedbackDraft.create(b.feedback(FeedbackScreen.AGENDA),"fixture",now).edit("B",now)
        val buffer=DraftWriteBuffer()
        buffer.offer(first)
        buffer.offer(second)
        buffer.offer(first.edit("A",now))
        assertEquals("A",buffer.take()?.text)
        assertEquals(second,buffer.take())
        assertNull(buffer.take())
    }
    @Test fun staleRevisionCannotReplaceLatest() {
        val first=FeedbackDraft.create(a.feedback(FeedbackScreen.AGENDA),"fixture",now)
        val latest=first.edit("A",now).edit("AB",now)
        val buffer=DraftWriteBuffer()
        buffer.offer(latest)
        buffer.offer(first)
        assertEquals(latest,buffer.take())
    }
    @Test(expected=IllegalArgumentException::class) fun sameUuidCannotChangeWorkspace() {
        val first=FeedbackDraft.create(a.feedback(FeedbackScreen.AGENDA),"fixture",now)
        val buffer=DraftWriteBuffer()
        buffer.offer(first)
        buffer.offer(first.copy(context=b.feedback(FeedbackScreen.AGENDA)))
    }
}

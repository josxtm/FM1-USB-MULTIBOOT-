package com.josxtm.visorpr.features.feedback

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test

class GuardedFeedbackTransportTest {
    private class Remote:PrivateFeedbackTransport {
        var calls=0
        var onCall:()->Unit={}
        override suspend fun inspect():DestinationObservation {
            calls++;onCall();return DestinationObservation(3,4,"main","private",true)
        }
        override suspend fun read(path:String):RemoteFile { calls++;onCall();return RemoteFile.Missing }
        override suspend fun create(path:String,bytes:ByteArray) { calls++;onCall() }
    }
    @Test fun revokedBeforeOperationMakesNoRequest()=runBlocking {
        val remote=Remote()
        val transport=GuardedFeedbackTransport(remote){false}
        assertTrue(runCatching { transport.inspect() }.exceptionOrNull() is CancellationException)
        assertTrue(runCatching { transport.read("notes/test.json") }.exceptionOrNull() is CancellationException)
        assertTrue(runCatching { transport.create("notes/test.json",byteArrayOf(1)) }.exceptionOrNull() is CancellationException)
        assertTrue(remote.calls==0)
    }
    @Test fun revokedDuringWriteStopsFurtherRequests()=runBlocking {
        val remote=Remote()
        var valid=true
        remote.onCall={valid=false}
        val transport=GuardedFeedbackTransport(remote){valid}
        assertTrue(runCatching { transport.create("notes/test.json",byteArrayOf(1)) }.exceptionOrNull() is CancellationException)
        assertTrue(runCatching { transport.read("notes/test.json") }.exceptionOrNull() is CancellationException)
        assertTrue(remote.calls==1)
    }
    @Test fun validSessionCanInspectReadAndCreate()=runBlocking {
        val remote=Remote()
        val transport=GuardedFeedbackTransport(remote){true}
        assertTrue(transport.inspect().visibility=="private")
        assertTrue(transport.read("notes/test.json")==RemoteFile.Missing)
        transport.create("notes/test.json",byteArrayOf(1))
        assertTrue(remote.calls==3)
    }
}

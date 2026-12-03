package com.josxtm.visorpr.adapters.fm1

import java.time.Instant
import java.util.Base64
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import kotlinx.coroutines.runBlocking

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class Fm1CurrentReaderTest {
    private val rev="a".repeat(40)
    private val now=Instant.parse("2026-12-01T22:00:00Z")
    private fun envelope(path:String,json:String):String {
        val bytes=json.toByteArray()
        return JSONObject().put("path",path).put("type","file").put("encoding","base64")
            .put("sha",gitBlobSha(bytes)).put("size",bytes.size).put("content",Base64.getEncoder().encodeToString(bytes)).toString()
    }
    private fun json(path:String):String=when {
        path.endsWith("god-mode-topology.json") -> """{"schema":1,"status":"proposed","nodes":[{"id":"orders"},{"id":"analyzer"}],"edges":[{"id":"orders:analyzer:order","source":"orders","target":"analyzer","kind":"order","status":"declared"}]}"""
        path.contains("god-mode-events") -> """{"schema":1,"node":"analyzer","events":[]}"""
        else -> """{"schema":1,"key":"${path.substringAfterLast('/').removeSuffix(".json")}"}"""
    }
    private fun transport(seen:MutableList<String>,mutate:(String,String)->String={_,body->body})=object:Fm1PublicTransport {
        override suspend fun get(path:String):String {
            seen+=path
            if(path==fm1PublicRef) return """{"ref":"refs/heads/fm1-dashboard-status","object":{"type":"commit","sha":"$rev"}}"""
            val file=fm1PublicPaths.single { fm1ContentPath(it,rev)==path }
            return mutate(file,envelope(file,json(file)))
        }
    }
    @Test fun gitBlobHashMatchesKnownEmptyBlob() {
        assertEquals("e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",gitBlobSha(byteArrayOf()))
    }
    @Test fun readsOnlyPinnedAllowlistedDocuments()=runBlocking {
        val seen=mutableListOf<String>()
        val snapshot=Fm1CurrentReader(transport(seen)){now}.read()
        assertEquals(listOf(fm1PublicRef)+fm1PublicPaths.map { fm1ContentPath(it,rev) },seen)
        assertEquals(rev,snapshot.result.graph.revision)
        assertEquals(2,snapshot.result.graph.nodes.size)
        assertEquals(1,snapshot.result.graph.edges.size)
        assertEquals(0,snapshot.result.graph.events.size)
        assertEquals(fm1PublicPaths.size,snapshot.result.sourceBlobs.size)
        assertEquals(now,snapshot.observedAt)
    }
    @Test fun unchangedRevisionChecksOnlyReference()=runBlocking {
        val seen=mutableListOf<String>()
        val first=Fm1CurrentReader(transport(seen)){now}.read()
        seen.clear()
        val second=Fm1CurrentReader(transport(seen)){now.plusSeconds(120)}.read(first)
        assertEquals(listOf(fm1PublicRef),seen)
        assertSame(first.result,second.result)
        assertEquals(first.observedAt,second.observedAt)
        assertEquals(now.plusSeconds(120),second.checkedAt)
    }
    @Test fun rejectsTamperedBlobAndPath() {
        val path=fm1PublicPaths.first()
        val valid=JSONObject(envelope(path,json(path)))
        assertTrue(runCatching { verifiedFm1Document(rev,path,valid.put("sha","b".repeat(40)).toString()) }.isFailure)
        assertTrue(runCatching { verifiedFm1Document(rev,path,valid.put("path","other").toString()) }.isFailure)
    }
    @Test fun failedDocumentRejectsWholeSnapshot()=runBlocking {
        val reader=Fm1CurrentReader(transport(mutableListOf()){path,body ->
            if(path==fm1PublicPaths.last()) JSONObject(body).put("size",0).toString() else body
        }){now}
        assertTrue(runCatching { reader.read() }.isFailure)
    }
    @Test fun arbitraryPathsAndBranchReferencesRejected() {
        assertTrue(allowedFm1PublicGet(fm1PublicRef))
        assertTrue(allowedFm1PublicGet(fm1ContentPath(fm1PublicPaths.first(),rev)))
        assertFalse(allowedFm1PublicGet(fm1ContentPath(fm1PublicPaths.first(),rev).replace(rev,"main")))
        assertFalse(allowedFm1PublicGet("/repos/other/project/contents/dashboard/data/god-mode-topology.json?ref=$rev"))
        assertFalse(allowedFm1PublicGet("/repos/josxtm/FM1-USB-MULTIBOOT-/contents/README.md?ref=$rev"))
    }
}

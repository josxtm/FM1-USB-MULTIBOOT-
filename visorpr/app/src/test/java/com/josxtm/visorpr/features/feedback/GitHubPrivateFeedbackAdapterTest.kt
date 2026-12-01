package com.josxtm.visorpr.features.feedback

import java.util.UUID
import java.util.Base64
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import kotlinx.coroutines.runBlocking
import com.josxtm.visorpr.adapters.fm1.gitBlobSha

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class GitHubPrivateFeedbackAdapterTest {
    private val note=UUID.randomUUID()
    private val path="notes/$note.json"
    private val prefix="/repos/josxtm/VisorPR-feedback"
    private val commit="a".repeat(40)
    private val binding=FeedbackAppBinding(ApprovedFeedbackDestination(10,20,"main"),30,40,50)
    private inner class Api:FeedbackApiExchange {
        var privateRepo=true
        var appId=40L
        var count=1
        var extraPermission=false
        var push=true
        var corrupt=false
        var saved:ByteArray?=null
        var writes=0
        val requests=mutableListOf<String>()
        var payload:JSONObject?=null
        private fun repo()=JSONObject().put("id",10).put("full_name",FeedbackEndpointPolicy.REPOSITORY)
            .put("private",privateRepo).put("archived",false).put("visibility",if(privateRepo)"private" else "public")
            .put("permissions",JSONObject().put("push",push))
        override suspend fun get(path:String):FeedbackApiReply {
            requests+=path
            val body=when(path) {
                "/user" -> """{"id":30}"""
                "/user/installations?per_page=100&page=1" -> """{"total_count":1,"installations":[{"id":20,"app_id":$appId,"repository_selection":"selected","suspended_at":null,"permissions":{"contents":"write","metadata":"read"${if(extraPermission) ",\"issues\":\"write\"" else ""}}}]}"""
                "/user/installations/20/repositories?per_page=100&page=1" -> """{"total_count":$count,"repositories":[${repo()}]}"""
                prefix -> repo().toString()
                "$prefix/git/ref/heads/main" -> """{"ref":"refs/heads/main","object":{"type":"commit","sha":"$commit"}}"""
                "$prefix/contents/${this@GitHubPrivateFeedbackAdapterTest.path}?ref=$commit" -> {
                    val bytes=saved ?: return FeedbackApiReply(404,"{}")
                    JSONObject().put("path",this@GitHubPrivateFeedbackAdapterTest.path).put("type","file").put("encoding","base64")
                        .put("size",bytes.size).put("sha",if(corrupt)"b".repeat(40) else gitBlobSha(bytes))
                        .put("content",Base64.getEncoder().encodeToString(bytes)).toString()
                }
                else -> error("Unexpected fixture request")
            }
            return FeedbackApiReply(200,body)
        }
        override suspend fun create(path:String,body:String):FeedbackApiReply {
            assertEquals("$prefix/contents/${this@GitHubPrivateFeedbackAdapterTest.path}",path)
            writes++
            val json=JSONObject(body)
            payload=json
            val bytes=Base64.getDecoder().decode(json.getString("content"))
            saved=bytes
            return FeedbackApiReply(201,JSONObject().put("commit",JSONObject().put("sha",commit))
                .put("content",JSONObject().put("path",this@GitHubPrivateFeedbackAdapterTest.path).put("sha",gitBlobSha(bytes))).toString())
        }
    }
    @Test fun createsOnlyThenVerifiesPinnedBytes()=runBlocking {
        val api=Api()
        val adapter=GitHubPrivateFeedbackAdapter(binding,note,api)
        val bytes="fixture".toByteArray()
        adapter.create(path,bytes)
        assertEquals(1,api.writes)
        assertFalse(api.payload!!.has("sha"))
        assertEquals("main",api.payload!!.getString("branch"))
        assertEquals(RemoteFile.Present(sha256(bytes),commit),adapter.read(path))
        assertTrue(api.requests.contains("$prefix/contents/$path?ref=$commit"))
    }
    @Test fun existingFileNeverOverwritten()=runBlocking {
        val api=Api().apply { saved="old".toByteArray() }
        val adapter=GitHubPrivateFeedbackAdapter(binding,note,api)
        assertTrue(runCatching { adapter.create(path,"new".toByteArray()) }.exceptionOrNull() is FeedbackConflict)
        assertEquals(0,api.writes)
    }
    @Test fun publicRepoWrongAppExcessPermissionsOrMultipleReposBlocked()=runBlocking {
        val cases=listOf(Api().apply { privateRepo=false },Api().apply { appId=50 },
            Api().apply { count=2 },Api().apply { extraPermission=true },Api().apply { push=false })
        for(api in cases) {
            assertTrue(runCatching { GitHubPrivateFeedbackAdapter(binding,note,api).create(path,"test".toByteArray()) }.isFailure)
            assertEquals(0,api.writes)
        }
    }
    @Test fun foreignNoteAndOversizedContentRejectedBeforeNetwork()=runBlocking {
        val api=Api()
        val adapter=GitHubPrivateFeedbackAdapter(binding,note,api)
        assertTrue(runCatching { adapter.create("notes/${UUID.randomUUID()}.json",byteArrayOf(1)) }.isFailure)
        assertTrue(runCatching { adapter.create(path,ByteArray(FeedbackEndpointPolicy.MAX_MANIFEST_BYTES+1)) }.isFailure)
        assertTrue(api.requests.isEmpty())
        assertEquals(0,api.writes)
    }
    @Test fun blobMismatchRejected()=runBlocking {
        val api=Api().apply { saved="fixture".toByteArray(); corrupt=true }
        assertTrue(runCatching { GitHubPrivateFeedbackAdapter(binding,note,api).read(path) }.isFailure)
        assertEquals(0,api.writes)
    }
}

package com.josxtm.visorpr.features.feedback

import java.util.UUID
import java.util.Base64
import org.json.JSONObject
import com.josxtm.visorpr.adapters.fm1.gitBlobSha

// Binding comes from a separately authorized Feedback App B. Never reuse
// Reader App A credentials. This object alone is not proof of authorization.
data class FeedbackAppBinding(val destination:ApprovedFeedbackDestination,val accountId:Long,
    val feedbackAppId:Long,val readerAppId:Long) {
    init { require(accountId>0 && feedbackAppId>0 && readerAppId>0 && feedbackAppId!=readerAppId) }
}
data class FeedbackApiReply(val status:Int,val body:String,val nextPage:Boolean=false,val retryAfterSeconds:Long?=null)
interface FeedbackApiExchange {
    suspend fun get(path:String):FeedbackApiReply
    suspend fun create(path:String,body:String):FeedbackApiReply
}

private val commitPattern=Regex("[0-9a-f]{40}")
private const val prefix="/repos/${FeedbackEndpointPolicy.REPOSITORY}"

// Contents API adapter, deliberately not wired to a live HTTP exchange or to UI.
// The future exchange must use fixed HTTPS origin and separate, expiring App B
// credentials. Every operation is bound to this single note and destination.
class GitHubPrivateFeedbackAdapter(private val binding:FeedbackAppBinding,
    private val noteId:UUID,private val api:FeedbackApiExchange):PrivateFeedbackTransport {
    private val approved=binding.destination
    private val branchRef="$prefix/git/ref/heads/${approved.branch}"
    private fun checked(reply:FeedbackApiReply,expected:Int=200):JSONObject {
        if(reply.status!=expected) {
            if(reply.status in 400..599) throw FeedbackHttpFailure(reply.status,reply.retryAfterSeconds)
            error("Unexpected GitHub response")
        }
        require(reply.body.length<=2*1024*1024)
        return JSONObject(reply.body)
    }
    private fun checkRepo(row:JSONObject) {
        require(row.getLong("id")==approved.repositoryId &&
            row.getString("full_name")==FeedbackEndpointPolicy.REPOSITORY &&
            row.getBoolean("private") && !row.getBoolean("archived"))
    }
    private suspend fun verifyAccount() {
        require(checked(api.get("/user")).getLong("id")==binding.accountId)
    }
    private suspend fun branchHead():String {
        val ref=checked(api.get(branchRef))
        require(ref.getString("ref")=="refs/heads/${approved.branch}")
        val obj=ref.getJSONObject("object")
        require(obj.getString("type")=="commit")
        return obj.getString("sha").also { require(commitPattern.matches(it)) }
    }
    override suspend fun inspect():DestinationObservation {
        verifyAccount()
        val installations=api.get("/user/installations?per_page=100&page=1")
        val list=checked(installations)
        val rows=list.getJSONArray("installations")
        require(!installations.nextPage && list.getInt("total_count")==1 && rows.length()==1)
        val installation=rows.getJSONObject(0)
        require(installation.getLong("id")==approved.installationId &&
            installation.getLong("app_id")==binding.feedbackAppId &&
            installation.getString("repository_selection")=="selected" &&
            installation.has("suspended_at") && installation.isNull("suspended_at"))
        val permissions=installation.getJSONObject("permissions")
        require(permissions.getString("contents")=="write" && permissions.getString("metadata")=="read")
        require(permissions.keys().asSequence().all { it in setOf("contents","metadata") })
        val repos=api.get("/user/installations/${approved.installationId}/repositories?per_page=100&page=1")
        val directory=checked(repos)
        val items=directory.getJSONArray("repositories")
        require(!repos.nextPage && directory.getInt("total_count")==1 && items.length()==1)
        checkRepo(items.getJSONObject(0))
        val repository=checked(api.get(prefix))
        checkRepo(repository)
        require(repository.getString("visibility")=="private")
        // User access is an intersection of app and account permissions.
        require(repository.getJSONObject("permissions").getBoolean("push"))
        branchHead()
        verifyAccount()
        return DestinationObservation(approved.repositoryId,approved.installationId,approved.branch,"private",true)
    }
    private fun endpoint(path:String)=FeedbackEndpointPolicy.contentsPath(FeedbackEndpointPolicy.REPOSITORY,noteId,path)
    private fun limit(path:String)=if(path==FeedbackEndpointPolicy.manifestPath(noteId))
        FeedbackEndpointPolicy.MAX_MANIFEST_BYTES else FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES
    private fun verifyBytes(path:String,bytes:ByteArray) {
        require(bytes.size in 1..limit(path))
        if(path.startsWith("attachments/")) require(path.substringAfterLast('/').substringBefore('.')==sha256(bytes))
    }
    private suspend fun readAt(path:String,revision:String):RemoteFile {
        val response=api.get(endpoint(path)+"?ref=$revision")
        if(response.status==404) return RemoteFile.Missing
        val row=checked(response)
        require(row.getString("path")==path && row.getString("type")=="file" && row.getString("encoding")=="base64")
        val size=row.getInt("size")
        require(size in 1..limit(path))
        val encoded=row.getString("content").replace("\n","").replace("\r","")
        require(encoded.length<=((limit(path)+2)/3)*4)
        val bytes=Base64.getDecoder().decode(encoded)
        require(bytes.size==size && gitBlobSha(bytes)==row.getString("sha"))
        verifyBytes(path,bytes)
        return RemoteFile.Present(sha256(bytes),revision)
    }
    override suspend fun read(path:String):RemoteFile {
        endpoint(path)
        inspect()
        val revision=branchHead()
        val result=readAt(path,revision)
        inspect()
        return result
    }
    override suspend fun create(path:String,bytes:ByteArray) {
        val endpoint=endpoint(path)
        verifyBytes(path,bytes)
        // Explicit create-only semantics: no 'sha' (required to replace a file).
        // Recheck absence, identity, permissions and privacy just before request.
        if(read(path)!=RemoteFile.Missing) throw FeedbackConflict()
        inspect()
        val payload=JSONObject().put("message","Add VisorPR feedback file")
            .put("branch",approved.branch).put("content",Base64.getEncoder().encodeToString(bytes))
        val reply=checked(api.create(endpoint,payload.toString()),201)
        val commit=reply.getJSONObject("commit").getString("sha")
        require(commitPattern.matches(commit))
        val content=reply.getJSONObject("content")
        require(content.getString("path")==path && content.getString("sha")==gitBlobSha(bytes))
        inspect()
        val result=readAt(path,commit)
        require(result is RemoteFile.Present && result.sha256==sha256(bytes))
    }
}

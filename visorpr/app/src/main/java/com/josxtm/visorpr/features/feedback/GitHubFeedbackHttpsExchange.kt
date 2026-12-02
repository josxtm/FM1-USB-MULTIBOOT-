package com.josxtm.visorpr.features.feedback

import android.os.SystemClock
import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.net.URL
import java.nio.ByteBuffer
import java.nio.charset.CodingErrorAction
import java.time.Instant
import java.util.Base64
import java.util.UUID
import javax.net.ssl.HttpsURLConnection
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject

/**
 * Separate, in-memory authorization for App B. The caller must obtain the
 * token through App B's device flow and verify the binding with the adapter.
 * No token persistence, logging or implicit fallback to the reader.
 */
class FeedbackWriteLease internal constructor(
    val binding:FeedbackAppBinding,
    token:String,
    expiresInSeconds:Long,
    private val elapsed:()->Long={SystemClock.elapsedRealtime()}
) {
    private var secret:String?=token
    private val issuedAt=elapsed()
    private val deadline:Long
    init {
        require(token.matches(Regex("ghu_[A-Za-z0-9_]{16,256}"))) { "Feedback requires an App user token" }
        require(expiresInSeconds in 1..28800)
        deadline=Math.addExact(issuedAt,Math.multiplyExact(expiresInSeconds,1000L))
    }
    @Synchronized internal fun credential():String {
        val now=elapsed()
        check(now>=issuedAt && now<deadline) { "Feedback authorization expired" }
        return checkNotNull(secret) { "Feedback authorization revoked" }
    }
    @Synchronized fun revoke() { secret=null }
    override fun toString()="FeedbackWriteLease(redacted)"
}

/** The HTTP boundary repeats the allowlist even if an adapter is misused. */
internal class FeedbackHttpPolicy(private val binding:FeedbackAppBinding,private val note:UUID) {
    private val repo=FeedbackEndpointPolicy.REPOSITORY
    private val prefix="/repos/$repo"
    private val contentPrefix="$prefix/contents/"
    private val sha=Regex("[0-9a-f]{40}")
    private val approved=binding.destination

    fun getAllowed(path:String):Boolean {
        if(path in setOf("/user","/user/installations?per_page=100&page=1",
            "/user/installations/${approved.installationId}/repositories?per_page=100&page=1",
            prefix,"$prefix/git/ref/heads/${approved.branch}")) return true
        if(!path.startsWith(contentPrefix)) return false
        val relative=path.removePrefix(contentPrefix)
        val file=relative.substringBefore("?ref=")
        val revision=relative.substringAfter("?ref=","")
        return FeedbackEndpointPolicy.allowedPath(note,file) &&
            sha.matches(revision) && relative=="$file?ref=$revision"
    }
    fun validateCreate(path:String,body:String):ByteArray {
        require(path.startsWith(contentPrefix))
        val file=path.removePrefix(contentPrefix)
        require(FeedbackEndpointPolicy.allowedPath(note,file))
        require(body.length<=2*1024*1024)
        val json=JSONObject(body)
        require(json.keys().asSequence().toSet()==setOf("message","branch","content"))
        require(json.getString("message")=="Add VisorPR feedback file")
        require(json.getString("branch")==approved.branch)
        val limit=if(file==FeedbackEndpointPolicy.manifestPath(note))
            FeedbackEndpointPolicy.MAX_MANIFEST_BYTES else FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES
        val encoded=json.getString("content")
        require(encoded.length<=((limit+2)/3)*4)
        val bytes=Base64.getDecoder().decode(encoded)
        require(bytes.size in 1..limit)
        if(file.startsWith("attachments/")) require(file.substringAfterLast('/').substringBefore('.')==sha256(bytes))
        // Re-serialize known fields, never forward unknown JSON properties.
        return JSONObject().put("message","Add VisorPR feedback file")
            .put("branch",approved.branch).put("content",Base64.getEncoder().encodeToString(bytes))
            .toString().toByteArray(Charsets.UTF_8)
    }
}
internal fun feedbackRetryAfter(status:Int,header:String?,remaining:String?,reset:String?,now:Instant):Long? {
    if(status !in setOf(429,503,403)) return null
    val requested=if(header==null) 0L else header.toLongOrNull()?.takeIf { it>=0 }
        ?: return Long.MAX_VALUE
    val resetWait=if(remaining=="0") {
        val epoch=reset?.toLongOrNull() ?: return Long.MAX_VALUE
        val seconds=try { Math.subtractExact(epoch,now.epochSecond) } catch(_:ArithmeticException) { return Long.MAX_VALUE }
        if(seconds>=Long.MAX_VALUE-1) return Long.MAX_VALUE
        maxOf(0L,seconds)+1
    } else 0L
    return maxOf(requested,resetWait,if(status==429) 60L else 0L).takeIf { it>0 }
}
internal fun readFeedbackBody(input:InputStream,limit:Int=2*1024*1024):String {
    val out=ByteArrayOutputStream()
    val buffer=ByteArray(8192)
    while(true) {
        val n=input.read(buffer)
        if(n<0) break
        require(n>0 && out.size()+n<=limit) { "Feedback response exceeds limit" }
        out.write(buffer,0,n)
    }
    return Charsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT)
        .onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(out.toByteArray())).toString()
}

// Kept private: consumers get the verifying adapter, not raw HTTP access.
// No custom origins, redirects, request logging or insecure TLS overrides.
private class GitHubFeedbackHttpsExchange(private val lease:FeedbackWriteLease,note:UUID,
    private val writesEnabled:Boolean,
    private val stillAuthorized:suspend ()->Boolean={true}):FeedbackApiExchange {
    private val policy=FeedbackHttpPolicy(lease.binding,note)
    override suspend fun get(path:String):FeedbackApiReply {
        require(policy.getAllowed(path))
        return request("GET",path,null)
    }
    override suspend fun create(path:String,body:String):FeedbackApiReply {
        check(writesEnabled) { "Feedback writes disabled" }
        val payload=policy.validateCreate(path,body)
        return request("PUT",path,payload)
    }
    private suspend fun requireCurrent() {
        if(!stillAuthorized()) throw kotlinx.coroutines.CancellationException("Feedback scope changed")
        lease.credential()
    }
    private suspend fun request(method:String,path:String,payload:ByteArray?):FeedbackApiReply=withContext(Dispatchers.IO) {
        requireCurrent()
        val credential=lease.credential()
        val connection=URL("https://api.github.com"+path).openConnection() as HttpsURLConnection
        try {
            connection.requestMethod=method
            connection.instanceFollowRedirects=false
            connection.useCaches=false
            connection.connectTimeout=15000
            connection.readTimeout=15000
            connection.setRequestProperty("Accept","application/vnd.github+json")
            connection.setRequestProperty("X-GitHub-Api-Version","2022-11-28")
            connection.setRequestProperty("Authorization","Bearer $credential")
            if(payload!=null) {
                connection.doOutput=true
                connection.setRequestProperty("Content-Type","application/json; charset=utf-8")
                connection.setFixedLengthStreamingMode(payload.size)
                requireCurrent()
                connection.outputStream.use { it.write(payload) }
            }
            requireCurrent()
            val status=connection.responseCode
            require(status in 200..299 || status in 400..599) { "Unexpected GitHub response" }
            // Error bodies can contain server-generated sensitive details. Do
            // not retain them; the retry controller only needs status/headers.
            val body=if(status in 200..299) connection.inputStream.use { readFeedbackBody(it) } else "{}"
            val next=connection.getHeaderField("Link")?.contains("rel=\"next\"")==true
            val retry=feedbackRetryAfter(status,connection.getHeaderField("Retry-After"),
                connection.getHeaderField("X-RateLimit-Remaining"),connection.getHeaderField("X-RateLimit-Reset"),Instant.now())
            requireCurrent()
            FeedbackApiReply(status,body,next,retry)
        } finally { connection.disconnect() }
    }
}

/** No call site in the Android UI or a worker yet. Requires owner setup and
 * actual account/installation verification before enabling delivery. */
internal fun privateFeedbackTransport(lease:FeedbackWriteLease,note:UUID,
    stillAuthorized:suspend ()->Boolean):PrivateFeedbackTransport =
    GitHubPrivateFeedbackAdapter(lease.binding,note,GitHubFeedbackHttpsExchange(lease,note,true,stillAuthorized))

/** Authorization probe cannot issue PUT, even if an adapter is misused. */
internal suspend fun inspectFeedbackAuthorization(lease:FeedbackWriteLease):DestinationObservation {
    val note=UUID.randomUUID()
    val adapter=GitHubPrivateFeedbackAdapter(lease.binding,note,GitHubFeedbackHttpsExchange(lease,note,false))
    return adapter.inspect()
}

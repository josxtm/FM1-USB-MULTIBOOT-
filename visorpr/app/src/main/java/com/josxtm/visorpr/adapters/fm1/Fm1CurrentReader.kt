package com.josxtm.visorpr.adapters.fm1

import java.net.URL
import javax.net.ssl.HttpsURLConnection
import java.time.Instant
import java.util.Base64
import java.security.MessageDigest
import java.nio.ByteBuffer
import java.nio.charset.CodingErrorAction
import org.json.JSONObject
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

private const val prefix = "/repos/josxtm/FM1-USB-MULTIBOOT-"
const val fm1PublicRef = "$prefix/git/ref/heads/fm1-dashboard-status"
private val shaPattern = Regex("[0-9a-f]{40}")
val fm1PublicPaths = listOf(
    "dashboard/data/god-mode-topology.json",
    "dashboard/data/god-mode-events/analyzer.json",
    "dashboard/data/status/analyzer.json",
    "dashboard/data/status/practice.json",
    "dashboard/data/status/knowledge-radar.json",
    "dashboard/data/status/wifi.json",
    "dashboard/data/status/agenda.json"
)
fun fm1ContentPath(path:String,revision:String):String {
    require(path in fm1PublicPaths && shaPattern.matches(revision))
    return "$prefix/contents/$path?ref=$revision"
}
fun allowedFm1PublicGet(path:String):Boolean {
    if(path==fm1PublicRef) return true
    val revision=path.substringAfterLast("?ref=")
    return shaPattern.matches(revision) && fm1PublicPaths.any { path==fm1ContentPath(it,revision) }
}
interface Fm1PublicTransport { suspend fun get(path:String):String }

// No credentials, arbitrary hosts, write methods, or redirects.
class GitHubFm1PublicTransport: Fm1PublicTransport {
    override suspend fun get(path:String):String=withContext(Dispatchers.IO) {
        require(allowedFm1PublicGet(path))
        val connection=URL("https://api.github.com"+path).openConnection() as HttpsURLConnection
        try {
            connection.requestMethod="GET"
            connection.instanceFollowRedirects=false
            connection.connectTimeout=10000
            connection.readTimeout=10000
            connection.setRequestProperty("Accept","application/vnd.github+json")
            connection.setRequestProperty("X-GitHub-Api-Version","2022-11-28")
            val status=connection.responseCode
            if(status!=200) {
                val now=Instant.now()
                val retry=connection.getHeaderField("Retry-After")?.toLongOrNull()
                val reset=connection.getHeaderField("X-RateLimit-Reset")?.toLongOrNull()
                val retryAt=when {
                    retry!=null && retry in 1..86400 -> now.plusSeconds(retry)
                    status in setOf(403,429) && connection.getHeaderField("X-RateLimit-Remaining")=="0" && reset!=null ->
                        Instant.ofEpochSecond(reset.coerceIn(now.epochSecond+60,now.epochSecond+86400))
                    status in setOf(403,429) -> now.plusSeconds(300)
                    else -> null
                }
                throw Fm1PublicReadFailure(status,retryAt)
            }
            val bytes=connection.inputStream.use { input ->
                val out=java.io.ByteArrayOutputStream()
                val buffer=ByteArray(8192)
                while(true) {
                    val count=input.read(buffer)
                    if(count<0) break
                    require(count>0 && out.size()+count<=1024*1024) { "FM1 response exceeds limit" }
                    out.write(buffer,0,count)
                }
                out.toByteArray()
            }
            strictUtf8(bytes)
        } finally { connection.disconnect() }
    }
}
class Fm1PublicReadFailure(val status:Int,val retryAt:Instant?=null):Exception("FM1 public read HTTP $status")
private fun strictUtf8(bytes:ByteArray):String=Charsets.UTF_8.newDecoder()
    .onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT)
    .decode(ByteBuffer.wrap(bytes)).toString()
fun gitBlobSha(bytes:ByteArray):String {
    val digest=MessageDigest.getInstance("SHA-1")
    digest.update("blob ${bytes.size}\u0000".toByteArray(Charsets.UTF_8))
    return digest.digest(bytes).joinToString("") { "%02x".format(it.toInt() and 255) }
}
fun verifiedFm1Document(revision:String,path:String,body:String):Fm1Document {
    require(path in fm1PublicPaths && shaPattern.matches(revision))
    val row=JSONObject(body)
    require(row.getString("path")==path && row.getString("type")=="file" && row.getString("encoding")=="base64")
    val sha=row.getString("sha")
    val size=row.getInt("size")
    require(shaPattern.matches(sha) && size in 1..524288)
    val raw=row.getString("content").replace("\n","").replace("\r","")
    require(raw.length<=700000)
    val bytes=Base64.getDecoder().decode(raw)
    require(bytes.size==size && gitBlobSha(bytes)==sha) { "FM1 blob mismatch" }
    return Fm1Document(revision,path,sha,strictUtf8(bytes))
}
data class Fm1CurrentSnapshot(val result:Fm1ReadResult,val observedAt:Instant,val checkedAt:Instant=observedAt)
class Fm1CurrentReader(private val transport:Fm1PublicTransport,private val clock:()->Instant={Instant.now()}) {
    suspend fun read(previous:Fm1CurrentSnapshot?=null):Fm1CurrentSnapshot {
        val ref=JSONObject(transport.get(fm1PublicRef))
        require(ref.getString("ref")=="refs/heads/fm1-dashboard-status")
        val obj=ref.getJSONObject("object")
        val revision=obj.getString("sha")
        require(obj.getString("type")=="commit" && shaPattern.matches(revision))
        if(previous?.result?.graph?.revision==revision) return previous.copy(checkedAt=clock())
        // Pin every request to the same commit, even if the branch moves mid-read.
        val docs=fm1PublicPaths.mapNotNull { path ->
            try { verifiedFm1Document(revision,path,transport.get(fm1ContentPath(path,revision))) }
            catch(failure:Fm1PublicReadFailure) {
                if(path.endsWith("/agenda.json") && failure.status==404) null else throw failure
            }
        }
        val now=clock()
        return Fm1CurrentSnapshot(Fm1TelemetryReader.read(revision,docs,now),now)
    }
}

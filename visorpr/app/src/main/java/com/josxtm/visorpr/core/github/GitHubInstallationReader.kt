package com.josxtm.visorpr.core.github

import java.net.URL
import javax.net.ssl.HttpsURLConnection
import org.json.JSONObject
import java.time.Instant
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

data class GitHubReadResponse(val body: String, val link: String?)
interface InstallationReadTransport {
    suspend fun get(path: String): GitHubReadResponse
}
class GitHubReadFailure(val status: Int,val retryAt:Instant?=null) : Exception("GitHub read failed: HTTP $status")

// The token is injected by the future authenticated session, never embedded or logged.
// Requests are GET only, fixed HTTPS origin, with redirects disabled.
class GitHubInstallationTransport(private val token: () -> String,
    private val repository: AuthorizedRepository? = null) : InstallationReadTransport {
    override suspend fun get(path: String): GitHubReadResponse = withContext(Dispatchers.IO) {
        val directory = path.matches(Regex("/user/installations(?:/[1-9][0-9]*/repositories)?\\?per_page=100&page=[1-9][0-9]*"))
        require(path == "/user" || directory || (repository != null && isAllowedRepositoryRead(repository,path)))
        val credential = token()
        require(credential.isNotBlank())
        val connection = URL("https://api.github.com" + path).openConnection() as HttpsURLConnection
        try {
            connection.requestMethod = "GET"
            connection.instanceFollowRedirects = false
            connection.connectTimeout = 15000
            connection.readTimeout = 15000
            connection.setRequestProperty("Accept","application/vnd.github+json")
            connection.setRequestProperty("X-GitHub-Api-Version","2022-11-28")
            connection.setRequestProperty("Authorization","Bearer $credential")
            val status = connection.responseCode
            if(status != 200) {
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
                throw GitHubReadFailure(status,retryAt)
            }
            val bytes = connection.inputStream.use { input ->
                val out = java.io.ByteArrayOutputStream()
                val buffer = ByteArray(8192)
                while (true) {
                    val count = input.read(buffer)
                    if (count < 0) break
                    require(out.size() + count <= 8 * 1024 * 1024) { "Response exceeds limit" }
                    out.write(buffer,0,count)
                }
                out.toByteArray()
            }
            GitHubReadResponse(bytes.toString(Charsets.UTF_8), connection.getHeaderField("Link"))
        } finally { connection.disconnect() }
    }
}

class GitHubInstallationReader(private val transport: InstallationReadTransport) : InstallationDirectory {
    private fun next(link: String?) = link?.contains("rel=\"next\"") == true
    override suspend fun installations(page: Int): Page<Long> {
        require(page > 0)
        val r = transport.get("/user/installations?per_page=100&page=$page")
        val array = JSONObject(r.body).getJSONArray("installations")
        return Page((0 until array.length()).map { array.getJSONObject(it).getLong("id") },next(r.link))
    }
    override suspend fun repositories(installation: Long,page: Int): Page<AuthorizedRepository> {
        require(installation > 0 && page > 0)
        val r = transport.get("/user/installations/$installation/repositories?per_page=100&page=$page")
        val array = JSONObject(r.body).getJSONArray("repositories")
        return Page((0 until array.length()).map { i ->
            val item = array.getJSONObject(i)
            AuthorizedRepository(item.getLong("id"),item.getString("full_name"),
                item.getBoolean("private"),item.getBoolean("archived"))
        },next(r.link))
    }
}

package com.josxtm.visorpr.core.github

import com.josxtm.visorpr.core.PrLifecycle
import org.json.JSONArray
import org.json.JSONObject
import java.time.Instant

private const val pullQuery = "/pulls?state=all&sort=updated&direction=desc&per_page=50&page=1"
private val shaPattern=Regex("[0-9a-f]{40}")
fun isAllowedRepositoryRead(repository:AuthorizedRepository,path:String):Boolean {
    val prefix="/repos/${repository.fullName}"
    return path==prefix || path==prefix+pullQuery ||
        path.matches(Regex(Regex.escape(prefix)+"/commits/[0-9a-f]{40}/check-runs\\?filter=latest&per_page=100&page=1"))
}
data class ObservedPull(val number:Int,val title:String,val head:String,val base:String,val headSha:String,
    val lifecycle:PrLifecycle,val updatedAt:Instant,val headRepository:String? = null) {
    init { require(number>0 && title.isNotBlank() && head.isNotBlank() && base.isNotBlank() && shaPattern.matches(headSha)) }
}
data class PullSnapshot(val repository:AuthorizedRepository,val observedAt:Instant,val pulls:List<ObservedPull>,val moreAvailable:Boolean)
data class ObservedCheck(val name:String,val status:String,val conclusion:String?,
    val startedAt:Instant?=null,val completedAt:Instant?=null)
data class PullChecks(val number:Int,val headSha:String,val observedAt:Instant,val runs:List<ObservedCheck>,val moreAvailable:Boolean)

fun decodePull(row:JSONObject,repository:AuthorizedRepository):ObservedPull {
    val base=row.getJSONObject("base")
    require(base.getJSONObject("repo").getLong("id")==repository.id)
    val head=row.getJSONObject("head")
    val lifecycle=when {
        row.getString("state")=="open" -> if(row.optBoolean("draft",false)) PrLifecycle.DRAFT else PrLifecycle.OPEN
        row.getString("state")=="closed" && row.has("merged_at") && !row.isNull("merged_at") -> PrLifecycle.MERGED
        row.getString("state")=="closed" && row.has("merged_at") -> PrLifecycle.CLOSED
        else -> PrLifecycle.UNKNOWN
    }
    return ObservedPull(row.getInt("number"),row.getString("title"),head.getString("ref"),base.getString("ref"),
        head.getString("sha"),lifecycle,Instant.parse(row.getString("updated_at")),
        head.optJSONObject("repo")?.optString("full_name")?.takeIf { it.matches(Regex("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")) })
}
class RepositoryPullReader(private val repository:AuthorizedRepository,private val transport:InstallationReadTransport,
    private val clock:()->Instant={Instant.now()}) {
    private val prefix="/repos/${repository.fullName}"
    private suspend fun verifyRepository() {
        val row=JSONObject(transport.get(prefix).body)
        require(row.getLong("id")==repository.id && row.getString("full_name").equals(repository.fullName,true) &&
            row.getBoolean("private")==repository.private) { "Repository identity or visibility changed" }
    }
    suspend fun readPulls():PullSnapshot {
        verifyRepository()
        val response=transport.get(prefix+pullQuery)
        val rows=JSONArray(response.body)
        require(rows.length()<=50)
        val pulls=(0 until rows.length()).map { decodePull(rows.getJSONObject(it),repository) }
        require(pulls.map { it.number }.distinct().size==pulls.size)
        verifyRepository()
        return PullSnapshot(repository,clock(),pulls,response.link?.contains("rel=\"next\"")==true)
    }
    suspend fun readChecks(pull:ObservedPull):PullChecks {
        verifyRepository()
        val checks=readChecksForHead(pull)
        verifyRepository()
        return checks
    }
    // One bounded, verified batch for the current page; no N*2 metadata calls.
    // Open/draft PRs first; duplicate SHAs share the same observed checks.
    suspend fun readCheckBatch(snapshot:PullSnapshot):Map<Int,PullChecks> {
        require(snapshot.repository==repository && snapshot.pulls.size<=50)
        verifyRepository()
        val result=linkedMapOf<Int,PullChecks>()
        val bySha=mutableMapOf<String,PullChecks>()
        val missing=mutableSetOf<String>()
        val ordered=snapshot.pulls.sortedByDescending { it.lifecycle in setOf(PrLifecycle.OPEN,PrLifecycle.DRAFT) }
        for(pull in ordered) {
            if(pull.headSha in missing) continue
            val checks=bySha[pull.headSha]?.copy(number=pull.number) ?: try {
                readChecksForHead(pull).also { bySha[pull.headSha]=it }
            } catch(failure:GitHubReadFailure) {
                // A missing commit/check endpoint is unknown, never green.
                if(failure.status==404) { missing+=pull.headSha; continue }
                throw failure
            }
            result[pull.number]=checks
        }
        verifyRepository()
        return result.toMap()
    }
    private suspend fun readChecksForHead(pull:ObservedPull):PullChecks {
        val response=transport.get(prefix+"/commits/${pull.headSha}/check-runs?filter=latest&per_page=100&page=1")
        val body=JSONObject(response.body)
        val rows=body.getJSONArray("check_runs")
        require(rows.length()<=100)
        val checks=(0 until rows.length()).map {
            val row=rows.getJSONObject(it)
            require(row.getString("head_sha")==pull.headSha)
            ObservedCheck(row.getString("name"),row.getString("status"),
                if(row.isNull("conclusion")) null else row.getString("conclusion"),
                row.optString("started_at","").takeIf { it.isNotBlank() && it!="null" }?.let(Instant::parse),
                row.optString("completed_at","").takeIf { it.isNotBlank() && it!="null" }?.let(Instant::parse))
        }
        val total=body.getInt("total_count")
        require(total>=checks.size)
        return PullChecks(pull.number,pull.headSha,clock(),checks,total>checks.size || response.link?.contains("rel=\"next\"")==true)
    }
}

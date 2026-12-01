package com.josxtm.visorpr.core.github

import com.josxtm.visorpr.core.PrLifecycle
import kotlinx.coroutines.runBlocking
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class RepositoryPullReaderTest {
    private val repo=AuthorizedRepository(12,"owner/project",false)
    private val sha="a".repeat(40)
    private val metadata="""{"id":12,"full_name":"owner/project","private":false}"""
    private fun row(state:String="open",merged:String="null",draft:Boolean=false,baseId:Int=12)=
        """{"number":7,"title":"Fix","state":"$state","draft":$draft,"merged_at":$merged,"updated_at":"2026-01-01T00:00:00Z","head":{"ref":"fix","sha":"$sha"},"base":{"ref":"main","repo":{"id":$baseId}}}"""
    @Test fun lifecycleDistinguishesMergeAndDraft() {
        assertEquals(PrLifecycle.DRAFT,decodePull(JSONObject(row(draft=true)),repo).lifecycle)
        assertEquals(PrLifecycle.MERGED,decodePull(JSONObject(row("closed","\"2026-01-01T00:00:00Z\"")),repo).lifecycle)
        assertEquals(PrLifecycle.CLOSED,decodePull(JSONObject(row("closed")),repo).lifecycle)
    }
    @Test fun repositoryMismatchRejected() {
        assertTrue(runCatching { decodePull(JSONObject(row(baseId=99)),repo) }.isFailure)
    }
    @Test fun pathScopeRejectsOtherRepositoriesAndMutation() {
        assertTrue(isAllowedRepositoryRead(repo,"/repos/owner/project"))
        assertFalse(isAllowedRepositoryRead(repo,"/repos/owner/other"))
        assertFalse(isAllowedRepositoryRead(repo,"/repos/owner/project/contents/private"))
        assertFalse(isAllowedRepositoryRead(repo,"/repos/owner/project/../other"))
    }
    @Test fun readsRecentPullsWithExplicitPartialFlag() = runBlocking {
        val reader=RepositoryPullReader(repo,object:InstallationReadTransport {
            override suspend fun get(path:String)=if(path.endsWith("owner/project")) GitHubReadResponse(metadata,null)
                else GitHubReadResponse("[${row()}]","<https://api.github.com/example>; rel=\"next\"")
        })
        val snapshot=reader.readPulls()
        assertTrue(snapshot.moreAvailable)
        assertEquals(7,snapshot.pulls.single().number)
    }
    @Test fun checksRequireExactHeadAndNeverSynthesizeSuccess() = runBlocking {
        val reader=RepositoryPullReader(repo,object:InstallationReadTransport {
            override suspend fun get(path:String)=if(path.endsWith("owner/project")) GitHubReadResponse(metadata,null)
                else GitHubReadResponse("""{"total_count":1,"check_runs":[{"name":"old","status":"completed","conclusion":"success","head_sha":"${"b".repeat(40)}"}]}""",null)
        })
        assertTrue(runCatching { reader.readChecks(decodePull(JSONObject(row()),repo)) }.isFailure)
    }
    @Test fun identityChangeFailsClosed() = runBlocking {
        val reader=RepositoryPullReader(repo,object:InstallationReadTransport {
            override suspend fun get(path:String)=GitHubReadResponse("""{"id":99,"full_name":"owner/project","private":false}""",null)
        })
        assertTrue(runCatching { reader.readPulls() }.isFailure)
    }
}

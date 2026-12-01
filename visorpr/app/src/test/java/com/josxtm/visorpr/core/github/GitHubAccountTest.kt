package com.josxtm.visorpr.core.github

import com.josxtm.visorpr.core.FeedbackScreen
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class GitHubAccountTest {
    @Test fun accountIdentityComesFromAuthenticatedEndpoint()=runBlocking {
        val account=readGitHubAccount(object:InstallationReadTransport {
            override suspend fun get(path:String):GitHubReadResponse {
                assertEquals("/user",path)
                return GitHubReadResponse("""{"id":42,"login":"fixture-user"}""",null)
            }
        })
        assertEquals(GitHubAccount(42,"fixture-user"),account)
    }
    @Test fun invalidAccountRejected()=runBlocking {
        assertTrue(runCatching { readGitHubAccount(object:InstallationReadTransport {
            override suspend fun get(path:String)=GitHubReadResponse("""{"id":0,"login":"fixture"}""",null)
        }) }.isFailure)
    }
    @Test fun scopeUsesStableNumericIds() {
        val scope=RepositoryWorkspace(42,8)
        val context=scope.feedback(FeedbackScreen.RELATIONS,"PR #7")
        assertTrue(scope.owns(context))
        assertFalse(RepositoryWorkspace(43,8).owns(context))
        assertFalse(RepositoryWorkspace(42,9).owns(context))
        assertEquals("github-user:42",context.accountId)
        assertEquals("github-repo:8",context.repositoryId)
    }
}

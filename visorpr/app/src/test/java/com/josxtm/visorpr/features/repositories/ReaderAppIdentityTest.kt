package com.josxtm.visorpr.features.repositories

import com.josxtm.visorpr.core.github.*
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class ReaderAppIdentityTest {
    private fun transport(vararg replies:GitHubReadResponse)=object:InstallationReadTransport {
        var index=0
        override suspend fun get(path:String)=replies[index++]
    }
    @Test fun completeInstallationListIdentifiesApp()=runBlocking {
        assertEquals(7L,readSingleAppId(transport(
            GitHubReadResponse("""{"total_count":2,"installations":[{"app_id":7},{"app_id":7}]}""",null))))
    }
    @Test fun mixedMissingOrIncompleteAppIdsFailClosed()=runBlocking {
        for(body in listOf(
            """{"total_count":2,"installations":[{"app_id":7},{"app_id":8}]}""",
            """{"total_count":1,"installations":[{}]}""",
            """{"total_count":2,"installations":[{"app_id":7}]}""")) {
            assertNull(readSingleAppId(transport(GitHubReadResponse(body,null))))
        }
    }
    @Test fun completePaginationIdentifiesApp()=runBlocking {
        assertEquals(7L,readSingleAppId(transport(
            GitHubReadResponse("""{"total_count":2,"installations":[{"app_id":7}]}""","rel=\"next\""),
            GitHubReadResponse("""{"total_count":2,"installations":[{"app_id":7}]}""",null))))
    }
}

package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.PrLifecycle
import com.josxtm.visorpr.core.github.*
import com.josxtm.visorpr.features.repositories.RepositoryAccessState
import org.junit.Assert.*
import org.junit.Test
import java.time.Instant

class LiveRepositoryModelTest {
    private val now=Instant.parse("2026-01-01T00:00:00Z")
    private val repo=AuthorizedRepository(8,"owner/repo",true)
    private val pull=ObservedPull(7,"Fix","main","main","a".repeat(40),PrLifecycle.OPEN,now,"fork/repo")
    private val snapshot=PullSnapshot(repo,now,listOf(pull),false)
    private val state=RepositoryAccessState(connected=true,repositories=listOf(repo),selectedId=repo.id,pullSnapshot=snapshot,account=GitHubAccount(42,"fixture"))
    @Test fun onlyAuthorizedCurrentSnapshotVisible() {
        assertEquals(snapshot,authorizedSnapshot(state))
        assertNull(authorizedSnapshot(state.copy(connected=false)))
        assertNull(authorizedSnapshot(state.copy(account=null)))
        assertNull(authorizedSnapshot(state.copy(selectedId=9)))
        assertNull(authorizedSnapshot(state.copy(repositories=emptyList())))
        assertNull(authorizedSnapshot(state.copy(pullLoading=true)))
        assertNull(authorizedSnapshot(state.copy(loading=true)))
    }
    @Test fun workspaceSeparatesAccountsAndRepositories() {
        assertEquals(RepositoryWorkspace(42,8),authorizedWorkspace(state))
        assertEquals(RepositoryWorkspace(99,8),authorizedWorkspace(state.copy(account=GitHubAccount(99,"another"))))
        assertNull(authorizedWorkspace(state.copy(account=null)))
    }
    @Test fun graphUsesActualRepositoryAndDistinctBranchRoles() {
        val model=liveGraphPr(snapshot,pull)
        assertEquals("https://github.com/owner/repo/pull/7",model.url)
        assertEquals("fork/repo:main",model.head)
        assertEquals("owner/repo:main",model.base)
        assertNotEquals(model.headId,model.baseId)
        assertEquals(3,model.relations().nodes.size)
        assertTrue(model.relations().events.isEmpty())
    }
    @Test fun sameBranchNameWithoutForkStillHasDistinctRoles() {
        val same=pull.copy(headRepository=repo.fullName)
        val model=liveGraphPr(snapshot.copy(pulls=listOf(same)),same)
        assertNotEquals(model.headId,model.baseId)
        assertEquals(2,model.relations().edges.size)
    }
    @Test fun staleChecksNeverAttachedToSelectedHead() {
        val check=PullChecks(7,pull.headSha,now,listOf(ObservedCheck("build","completed","success")),false)
        assertEquals(check,matchingChecks(pull,check))
        assertNull(matchingChecks(pull,check.copy(number=8)))
        assertNull(matchingChecks(pull,check.copy(headSha="b".repeat(40))))
    }
    @Test fun cachedChecksMustMatchPrAndHead() {
        val valid=PullChecks(7,pull.headSha,now,listOf(ObservedCheck("build","completed","success")),false)
        assertEquals(valid,checksForPull(state.copy(checksByPull=mapOf(7 to valid)),pull))
        assertNull(checksForPull(state.copy(checksByPull=mapOf(7 to valid.copy(headSha="b".repeat(40)))),pull))
        assertNull(checksForPull(state.copy(checksByPull=mapOf(7 to valid.copy(number=8))),pull))
    }
    @Test fun partialAndUnknownChecksAreNotValidation() {
        val check=PullChecks(7,pull.headSha,now,listOf(ObservedCheck("build","completed","success")),true)
        assertEquals("Checks observados correctos (parcial)",observedChecksLabel(check))
        assertEquals("Sin checks observados · CI desconocido",observedChecksLabel(check.copy(runs=emptyList())))
        assertEquals("Checks con fallo (parcial)",observedChecksLabel(check.copy(runs=listOf(ObservedCheck("build","completed","failure")))))
    }
}

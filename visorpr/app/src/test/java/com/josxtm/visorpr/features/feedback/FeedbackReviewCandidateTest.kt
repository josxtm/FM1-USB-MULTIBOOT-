package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.*
import java.time.Instant
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class FeedbackReviewCandidateTest {
    private val now=Instant.parse("2026-12-01T22:00:00Z")
    private val draft=FeedbackDraft.create(FeedbackContext("account","repo",FeedbackScreen.AGENDA,"PR #7"),"fixture",now)
        .edit("prueba",now)
    private val build=FeedbackBuild(2,"a".repeat(40))
    @Test fun defaultReviewExcludesContextAndAttachments() {
        val result=buildReviewCandidate(draft,build,FeedbackConsent(true),emptyList())
        val json=JSONObject(result.manifest.bytes().toString(Charsets.UTF_8))
        assertEquals("prueba",json.getString("text"))
        assertFalse(json.has("repo_ref"))
        assertFalse(json.has("selected_object"))
        assertEquals(0,json.getJSONArray("attachments").length())
    }
    @Test fun utf8LimitAndMissingBuildProvenanceFailClosed() {
        val oversized=draft.edit("á".repeat(32769),now)
        assertTrue(runCatching { buildReviewCandidate(oversized,build,FeedbackConsent(true),emptyList()) }.isFailure)
        assertTrue(runCatching { FeedbackBuild(2,"") }.isFailure)
    }
    @Test fun explicitContextIncludedInExactManifest() {
        val result=buildReviewCandidate(draft,build,FeedbackConsent(true,repositoryContext=true),emptyList(),"owner/repo")
        val json=JSONObject(result.manifest.bytes().toString(Charsets.UTF_8))
        assertEquals("owner/repo",json.getString("repo_ref"))
        assertEquals("PR #7",json.getString("selected_object"))
        assertEquals(build.commit,json.getString("build_sha"))
    }
}

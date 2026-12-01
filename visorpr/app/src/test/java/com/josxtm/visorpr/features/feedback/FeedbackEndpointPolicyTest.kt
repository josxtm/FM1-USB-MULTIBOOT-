package com.josxtm.visorpr.features.feedback

import java.util.UUID
import org.junit.Assert.*
import org.junit.Test

class FeedbackEndpointPolicyTest {
    private val id = UUID.randomUUID()
    private val hash = "a".repeat(64)
    private val policy = FeedbackEndpointPolicy
    @Test fun approvedPaths() {
        val manifest = policy.manifestPath(id)
        assertEquals("/repos/${policy.REPOSITORY}/contents/$manifest",policy.contentsPath(policy.REPOSITORY,id,manifest))
        assertTrue(policy.allowedPath(id,policy.attachmentPath(id,hash,"png")))
    }
    @Test fun foreignUuidRejected() {
        val other=UUID.randomUUID()
        assertFalse(policy.allowedPath(other,policy.manifestPath(id)))
        assertFalse(policy.allowedPath(other,policy.attachmentPath(id,hash,"png")))
    }
    @Test fun arbitraryPathsRejected() {
        listOf("../notes/$id.json", "notes/$id.json?ref=main", "attachments/$id/../$hash.png", "attachments/$id/$hash.png/", "attachments/$id/$hash.exe", ".github/workflows/test.yml").forEach { assertFalse(policy.allowedPath(id,it)) }
    }
    @Test fun monitoredRepositoryRejected() {
        assertTrue(runCatching { policy.contentsPath("josxtm/FM1-USB-MULTIBOOT-",id,policy.manifestPath(id)) }.isFailure)
    }
    @Test fun remoteBudgetIsSeparateFromLocalBudget() {
        policy.checkBudget(1024,listOf(1024,1024))
        assertTrue(runCatching { policy.checkBudget(1,listOf(policy.MAX_ATTACHMENT_BYTES+1)) }.isFailure)
        assertTrue(runCatching { policy.checkBudget(1,List(3){policy.MAX_ATTACHMENT_BYTES}) }.isFailure)
        assertTrue(runCatching { policy.checkBudget(1,List(6){1}) }.isFailure)
    }
}

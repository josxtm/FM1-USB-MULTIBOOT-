package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.*
import java.time.Instant
import java.util.UUID
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class ManifestAndOutboxTest {
    @get:Rule val folder = TemporaryFolder()
    private val now = Instant.parse("2026-01-01T00:00:00Z")
    private val draft = FeedbackDraft.create(FeedbackContext("secret-account","local-id",FeedbackScreen.AGENDA,"PR #7"),"dev",now).edit("Prueba",now)
    private val build = FeedbackBuild(1,"a".repeat(40))
    private fun bundle(text: FeedbackDraft = draft) = buildFeedbackBundle(text,build,FeedbackConsent(true),emptyList())
    @Test fun noAccountOrSelectionWithoutConsent() {
        val json = JSONObject(bundle().manifest.bytes().toString(Charsets.UTF_8))
        assertFalse(json.has("accountId")); assertFalse(json.has("selected_object")); assertFalse(json.has("repo_ref"))
        assertEquals(draft.id.toString(),json.getString("id"))
    }
    @Test fun explicitRepositoryConsentRequired() {
        assertTrue(runCatching { buildFeedbackBundle(draft,build,FeedbackConsent(true),emptyList(),"owner/repo") }.isFailure)
    }
    @Test fun consentRequiredForText() {
        assertTrue(runCatching { buildFeedbackBundle(draft,build,FeedbackConsent(false),emptyList()) }.isFailure)
    }
    @Test fun pendingSurvivesReopeningAndDuplicateStage() {
        val root = folder.newFolder()
        LocalOutbox(root).stage(bundle())
        val reopened = LocalOutbox(root)
        reopened.stage(bundle())
        assertEquals(listOf(draft.id),reopened.pending())
        assertEquals(bundle().manifest.hash,reopened.read(draft.id)?.manifest?.hash)
    }
    @Test fun changedPendingManifestRejected() {
        val store = LocalOutbox(folder.newFolder())
        store.stage(bundle())
        assertTrue(runCatching { store.stage(bundle(draft.edit("cambio",now))) }.isFailure)
    }
    @Test fun badReceiptKeepsPending() {
        val store = LocalOutbox(folder.newFolder())
        store.stage(bundle())
        assertTrue(runCatching { store.acknowledge(DeliveryReceipt(draft.id,"a".repeat(40),"b".repeat(64))) }.isFailure)
        assertEquals(listOf(draft.id),store.pending())
    }
    @Test fun acknowledgedBundleCannotBeRestaged() {
        val store = LocalOutbox(folder.newFolder())
        store.stage(bundle())
        store.acknowledge(DeliveryReceipt(draft.id,"a".repeat(40),bundle().manifest.hash))
        store.stage(bundle())
        assertTrue(store.pending().isEmpty())
        assertTrue(runCatching { store.stage(bundle(draft.edit("changed",now))) }.isFailure)
    }
    @Test fun verifiedReceiptClearsPendingAndPersistsEvidence() {
        val root = folder.newFolder()
        val store = LocalOutbox(root)
        store.stage(bundle())
        store.acknowledge(DeliveryReceipt(draft.id,"a".repeat(40),bundle().manifest.hash))
        assertTrue(store.pending().isEmpty())
        assertTrue(java.io.File(root,"${draft.id}.receipt").isFile)
    }
}

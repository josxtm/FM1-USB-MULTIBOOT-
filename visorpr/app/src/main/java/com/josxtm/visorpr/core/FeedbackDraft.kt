package com.josxtm.visorpr.core

import java.time.Instant
import java.util.UUID

enum class FeedbackScreen { AGENDA, RELATIONS, SETTINGS }
data class FeedbackContext(
    val accountId: String,
    val repositoryId: String,
    val screen: FeedbackScreen,
    val selectedObject: String? = null
) {
    init { require(accountId.isNotBlank() && repositoryId.isNotBlank()) }
}
data class FeedbackDraft(
    val id: UUID,
    val context: FeedbackContext,
    val createdAt: Instant,
    val updatedAt: Instant,
    val appVersion: String,
    val text: String = "",
    val revision: Long = 0
) {
    init { require(appVersion.isNotBlank()); require(!updatedAt.isBefore(createdAt)); require(revision >= 0) }
    val canQueue: Boolean get() = text.isNotBlank()
    fun edit(newText: String, at: Instant): FeedbackDraft {
        require(!at.isBefore(updatedAt))
        return if (newText == text) this else copy(text = newText, updatedAt = at, revision = Math.addExact(revision, 1))
    }
    companion object {
        fun create(context: FeedbackContext, appVersion: String, now: Instant = Instant.now()) =
            FeedbackDraft(UUID.randomUUID(), context, now, now, appVersion)
    }
}

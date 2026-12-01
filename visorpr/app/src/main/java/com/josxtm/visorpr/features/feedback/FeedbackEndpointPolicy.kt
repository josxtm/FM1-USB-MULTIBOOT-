package com.josxtm.visorpr.features.feedback

import java.util.UUID

/** Restricts an eventual Contents API adapter to the approved dedicated repository.
 * This is not proof of GitHub permissions or repository visibility. */
object FeedbackEndpointPolicy {
    const val REPOSITORY = "josxtm/VisorPR-feedback"
    const val MAX_ATTACHMENT_BYTES = 1024 * 1024
    const val MAX_MANIFEST_BYTES = 256 * 1024
    const val MAX_NOTE_BYTES = 3 * 1024 * 1024
    private val hash = Regex("[0-9a-f]{64}")
    private val extensions = setOf("png", "jpg", "webp", "txt", "json", "mp4")
    fun manifestPath(id: UUID): String = "notes/$id.json"
    fun attachmentPath(id: UUID, sha256: String, extension: String): String {
        require(hash.matches(sha256) && extension in extensions)
        return "attachments/$id/$sha256.$extension"
    }
    fun allowedPath(id: UUID, path: String): Boolean {
        if (path == manifestPath(id)) return true
        val prefix = "attachments/$id/"
        if (!path.startsWith(prefix)) return false
        val name = path.removePrefix(prefix)
        return name.count { it == '.' } == 1 && hash.matches(name.substringBefore('.')) &&
            name.substringAfter('.') in extensions
    }
    fun contentsPath(repository: String, id: UUID, path: String): String {
        require(repository == REPOSITORY && allowedPath(id, path))
        return "/repos/$repository/contents/$path"
    }
    fun checkBudget(manifestBytes: Int, attachmentSizes: List<Int>) {
        require(manifestBytes in 1..MAX_MANIFEST_BYTES && attachmentSizes.size <= 5)
        require(attachmentSizes.all { it in 1..MAX_ATTACHMENT_BYTES })
        require(manifestBytes.toLong() + attachmentSizes.sumOf { it.toLong() } <= MAX_NOTE_BYTES)
    }
}

package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.FeedbackDraft
import org.json.JSONArray
import org.json.JSONObject

data class FeedbackBuild(val versionCode: Int, val commit: String) {
    init { require(versionCode > 0 && commit.matches(Regex("[0-9a-f]{40}"))) }
}
data class FeedbackConsent(val text: Boolean, val attachments: Boolean = false, val repositoryContext: Boolean = false)
data class ManifestAttachment(val file: DeliveryFile, val mime: String)

// Only explicit fields enter the manifest. No account IDs, device IDs, tokens, or diagnostics.
fun buildFeedbackBundle(draft: FeedbackDraft, build: FeedbackBuild, consent: FeedbackConsent,
    attachments: List<ManifestAttachment>, repositoryName: String? = null): FeedbackBundle {
    require(consent.text && draft.text.isNotBlank())
    require(attachments.isEmpty() || consent.attachments)
    require(repositoryName == null || consent.repositoryContext)
    require(repositoryName == null || repositoryName.matches(Regex("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")))
    val sorted = attachments.sortedBy { it.file.path }
    val array = JSONArray()
    for (item in sorted) {
        val ext = AttachmentPolicy.extension(item.mime,item.file.bytes())
        require(item.file.path == "attachments/${draft.id}/${item.file.hash}.$ext")
        array.put(JSONObject().put("path",item.file.path).put("sha256",item.file.hash)
            .put("mime",item.mime).put("bytes",item.file.size))
    }
    val json = JSONObject().put("schema_version",1).put("id",draft.id.toString())
        .put("created_at",draft.createdAt.toString()).put("app_version",draft.appVersion)
        .put("version_code",build.versionCode).put("build_sha",build.commit)
        .put("screen",draft.context.screen.name.lowercase(java.util.Locale.ROOT)).put("text",draft.text)
        .put("attachments",array).put("consent",JSONObject().put("text",true)
            .put("attachments",consent.attachments).put("repository_context",consent.repositoryContext))
    if (consent.repositoryContext && repositoryName != null) {
        json.put("repo_ref",repositoryName)
        draft.context.selectedObject?.let { json.put("selected_object",it) }
    }
    return FeedbackBundle(draft.id,sorted.map { it.file },DeliveryFile("notes/${draft.id}.json",json.toString().toByteArray(Charsets.UTF_8)))
}

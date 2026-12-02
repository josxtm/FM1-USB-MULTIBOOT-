package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.FeedbackDraft

/** Same serialization and budgets for a local preview and later consent gate. */
fun buildReviewCandidate(draft:FeedbackDraft,build:FeedbackBuild,consent:FeedbackConsent,
    attachments:List<ManifestAttachment>,repositoryName:String?=null):FeedbackBundle {
    require(draft.text.toByteArray(Charsets.UTF_8).size in 1..65536)
    require(attachments.size<=5)
    require(attachments.all { it.file.size in 1..FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES })
    val bundle=buildFeedbackBundle(draft,build,consent,attachments,repositoryName)
    FeedbackEndpointPolicy.checkBudget(bundle.manifest.size,bundle.attachments.map { it.size })
    return bundle
}

package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.FeedbackDraft
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import java.io.File
import java.util.UUID

data class ReviewedFeedbackPreview(val ticket:FeedbackReviewGate.Ticket,val bundle:FeedbackBundle)

// Caller is responsible for retrieving the current persisted note, selected
// attachment bytes and verified binding. This is a local staging boundary,
// not proof of consent or authorization outside that caller. No network.
// Use one instance per editor and serialize calls with its media/note operations.
class ReviewedFeedbackQueue(private val root:File,private val workspace:RepositoryWorkspace,
    private val binding:FeedbackAppBinding) {
    private val gate=FeedbackReviewGate()
    private val destination=binding.destination
    init {
        require(binding.accountId==workspace.accountId && destination.repositoryId!=workspace.repositoryId)
    }
    private val scopedRoot=File(root,"reviewed/${workspace.accountId}/${workspace.repositoryId}/${binding.feedbackAppId}/${destination.repositoryId}/${destination.installationId}/${destination.branch}")
    private val outbox=LocalOutbox(File(scopedRoot,"outbox"))

    private fun candidate(lease:EditorLease,draft:FeedbackDraft,build:FeedbackBuild,consent:FeedbackConsent,
        attachments:List<ManifestAttachment>,repositoryName:String?):FeedbackBundle {
        require(lease.workspace==workspace && workspace.owns(draft.context))
        require(draft.text.toByteArray(Charsets.UTF_8).size in 1..65536)
        require(attachments.size<=5)
        require(attachments.all { it.file.size in 1..FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES })
        val bundle=buildFeedbackBundle(draft,build,consent,attachments,repositoryName)
        FeedbackEndpointPolicy.checkBudget(bundle.manifest.size,bundle.attachments.map { it.size })
        return bundle
    }
    private fun identity(lease:EditorLease,draft:FeedbackDraft,bundle:FeedbackBundle)=FeedbackReviewIdentity(
        lease.instance,workspace.accountId,workspace.repositoryId,draft.id,draft.revision,
        destination.repositoryId,destination.installationId,destination.branch,bundle.manifest.hash)

    @Synchronized fun prepare(lease:EditorLease,draft:FeedbackDraft,build:FeedbackBuild,consent:FeedbackConsent,
        attachments:List<ManifestAttachment>,repositoryName:String?=null):ReviewedFeedbackPreview {
        gate.invalidate()
        val bundle=candidate(lease,draft,build,consent,attachments,repositoryName)
        return ReviewedFeedbackPreview(gate.begin(identity(lease,draft,bundle)),bundle)
    }
    @Synchronized fun confirm(ticket:FeedbackReviewGate.Ticket,lease:EditorLease,draft:FeedbackDraft,
        build:FeedbackBuild,consent:FeedbackConsent,attachments:List<ManifestAttachment>,
        explicitConsent:Boolean,repositoryName:String?=null):Boolean {
        if(!explicitConsent) {
            gate.confirm(ticket,ticket.identity,false)
            return false
        }
        val bundle=try { candidate(lease,draft,build,consent,attachments,repositoryName) }
            catch(failure:IllegalArgumentException) { gate.invalidate(); throw failure }
        if(!gate.confirm(ticket,identity(lease,draft,bundle),true)) return false
        outbox.stage(bundle)
        return true
    }
    @Synchronized fun cancelReview() { gate.invalidate() }
    // Read only within the configured origin/account/destination scope.
    fun pending():List<UUID> = outbox.pending()
    fun read(id:UUID):FeedbackBundle? = outbox.read(id)
}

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
    private val journal=DeliveryAttemptJournal(File(scopedRoot,"attempts"))

    private fun candidate(lease:EditorLease,draft:FeedbackDraft,build:FeedbackBuild,consent:FeedbackConsent,
        attachments:List<ManifestAttachment>,repositoryName:String?):FeedbackBundle {
        require(lease.workspace==workspace && workspace.owns(draft.context))
        return buildReviewCandidate(draft,build,consent,attachments,repositoryName)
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
    /** Explicit local staging of the same freshly reconstructed package the
     * user reviewed. The caller must own the editor and verified destination. */
    @Synchronized fun stageReviewed(lease:EditorLease,draft:FeedbackDraft,bundle:FeedbackBundle,
        expectedHash:String,explicitConsent:Boolean,now:java.time.Instant):Boolean {
        require(lease.workspace==workspace && workspace.owns(draft.context) && bundle.id==draft.id)
        if(!explicitConsent || bundle.manifest.hash!=expectedHash) return false
        FeedbackEndpointPolicy.checkBudget(bundle.manifest.size,bundle.attachments.map { it.size })
        if(status(bundle.id,expectedHash,now)!=FeedbackSyncStatus.Draft) return false
        val ticket=gate.begin(identity(lease,draft,bundle))
        if(!gate.confirm(ticket,identity(lease,draft,bundle),true)) return false
        outbox.stage(bundle)
        return true
    }
    /** Explicit delivery of an already staged exact package. The caller
     * serializes this with all editor operations and supplies a session-guarded
     * transport. No worker or automatic retry is created here. */
    internal suspend fun attemptReviewed(id:UUID,expectedHash:String,transport:PrivateFeedbackTransport,
        clock:()->java.time.Instant={java.time.Instant.now()}):FeedbackSyncStatus {
        val before=status(id,expectedHash,clock())
        if(!deliveryActionAllowed(before,true,true,false)) return before
        val controller=OutboxDeliveryController(outbox,journal,destination,transport,clock)
        val result=controller.attempt(id,expectedHash)
        return when(result) {
            OutboxDeliveryResult.ReviewRequired,OutboxDeliveryResult.NothingPending -> FeedbackSyncStatus.ReviewRequired
            else -> status(id,expectedHash,clock())
        }
    }
    @Synchronized fun cancelReview() { gate.invalidate() }
    // Read only within the configured origin/account/destination scope.
    fun pending():List<UUID> = outbox.pending()
    fun read(id:UUID):FeedbackBundle? = outbox.read(id)
    /** Read persisted evidence only. Caller supplies a freshly verified current
     * package hash; missing hash must not be presented as confirmed delivery. */
    @Synchronized fun status(id:UUID,currentHash:String?,now:java.time.Instant):FeedbackSyncStatus =
        try {
            val pending=outbox.read(id)
            val proof=outbox.receipt(id)
            val attempt=journal.read(id)
            if(attempt!=null && attempt.destination!=destination) FeedbackSyncStatus.ReviewRequired
            else if(proof!=null && attempt==null) FeedbackSyncStatus.ReviewRequired
            else feedbackSyncStatus(currentHash,pending?.manifest?.hash,
                proof?.let { SyncReceiptEvidence(it.manifestHash,it.manifestCommit) },
                attempt?.let { SyncAttemptEvidence(it.manifestHash,it.count,SyncAttemptPhase.valueOf(it.phase.name),it.notBefore) },
                false,now)
        } catch(_:Exception) { FeedbackSyncStatus.ReviewRequired }
}

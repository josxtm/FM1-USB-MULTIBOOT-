package com.josxtm.visorpr.features.feedback

import java.security.MessageDigest
import java.util.UUID
import java.time.Instant
import com.josxtm.visorpr.core.FeedbackDraft

fun sha256(bytes: ByteArray): String = MessageDigest.getInstance("SHA-256").digest(bytes)
    .joinToString("") { "%02x".format(it.toInt() and 255) }

data class ApprovedFeedbackDestination(val repositoryId: Long, val installationId: Long, val branch: String) {
    init { require(repositoryId > 0 && installationId > 0 && branch.matches(Regex("[A-Za-z0-9_-]+"))) }
}
data class DestinationObservation(val repositoryId: Long, val installationId: Long, val branch: String,
    val visibility: String, val contentsWrite: Boolean)
fun mayDeliver(approved: ApprovedFeedbackDestination, observed: DestinationObservation): Boolean =
    approved.repositoryId == observed.repositoryId && approved.installationId == observed.installationId &&
    approved.branch == observed.branch && observed.visibility == "private" && observed.contentsWrite

class DeliveryFile(val path: String, bytes: ByteArray) {
    private val payload = bytes.copyOf()
    val hash = sha256(payload)
    val size = payload.size
    fun bytes() = payload.copyOf()
}
class FeedbackBundle(val id: UUID, attachments: List<DeliveryFile>, val manifest: DeliveryFile) {
    val attachments = attachments.toList()
    init {
        require(manifest.path == "notes/$id.json" && manifest.size in 1..(256 * 1024))
        require(this.attachments.size <= 5 && this.attachments.sumOf { it.size.toLong() } <= 20L * 1024 * 1024)
        require(this.attachments.map { it.path }.toSet().size == this.attachments.size)
        require(this.attachments.all { it.size in 1..(10 * 1024 * 1024) &&
            it.path.matches(Regex("attachments/$id/${it.hash}\\.(png|jpg|webp|mp4|txt|json)")) })
    }
}
sealed interface RemoteFile {
    data object Missing : RemoteFile
    data class Present(val sha256: String, val commit: String) : RemoteFile
}
interface PrivateFeedbackTransport {
    suspend fun inspect(): DestinationObservation
    // Implementations must verify the configured private destination, branch and content.
    suspend fun read(path: String): RemoteFile
    // Create only; never overwrite. Conflicts/uncertain errors are reconciled via read.
    suspend fun create(path: String, bytes: ByteArray)
}
data class DeliveryReceipt(val noteId: UUID, val manifestCommit: String, val manifestHash: String)
class FeedbackConflict : Exception("Remote content differs; do not overwrite")
class PrivateFeedbackDelivery(private val approved: ApprovedFeedbackDestination, private val transport: PrivateFeedbackTransport) {
    private suspend fun checkDestination() {
        check(mayDeliver(approved,transport.inspect())) { "Private feedback destination not authorized" }
    }
    private fun verify(file: DeliveryFile, observed: RemoteFile.Present): RemoteFile.Present {
        if (file.hash != observed.sha256 || !observed.commit.matches(Regex("[0-9a-f]{40,64}"))) throw FeedbackConflict()
        return observed
    }
    private suspend fun put(file: DeliveryFile): RemoteFile.Present {
        checkDestination()
        when (val existing = transport.read(file.path)) {
            is RemoteFile.Present -> return verify(file,existing)
            RemoteFile.Missing -> Unit
        }
        checkDestination()
        // No blind retry on ambiguous write; next delivery must re-read first.
        transport.create(file.path,file.bytes())
        checkDestination()
        val remote = transport.read(file.path)
        check(remote is RemoteFile.Present) { "Remote write not confirmed" }
        return verify(file,remote)
    }
    suspend fun deliver(bundle: FeedbackBundle): DeliveryReceipt {
        FeedbackEndpointPolicy.checkBudget(bundle.manifest.size,bundle.attachments.map { it.size })
        checkDestination()
        // A conflicting manifest must be rejected before uploading attachments.
        val existing = transport.read(bundle.manifest.path)
        if (existing is RemoteFile.Present) {
            val confirmed = verify(bundle.manifest,existing)
            for (item in bundle.attachments) {
                checkDestination()
                val remote = transport.read(item.path)
                check(remote is RemoteFile.Present) { "Previously published attachment missing" }
                verify(item,remote)
            }
            return DeliveryReceipt(bundle.id,confirmed.commit,bundle.manifest.hash)
        }
        bundle.attachments.forEach { put(it) }
        val manifest = put(bundle.manifest)
        return DeliveryReceipt(bundle.id,manifest.commit,bundle.manifest.hash)
    }
}

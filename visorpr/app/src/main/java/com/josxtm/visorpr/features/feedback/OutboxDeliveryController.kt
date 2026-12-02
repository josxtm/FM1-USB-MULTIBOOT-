package com.josxtm.visorpr.features.feedback

import java.io.File
import java.io.FileOutputStream
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.time.Instant
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock

enum class AttemptPhase { IN_FLIGHT, RETRY, REVIEW }
data class DeliveryAttempt(val destination:ApprovedFeedbackDestination,val manifestHash:String,
    val count:Int,val phase:AttemptPhase,val notBefore:Instant?=null) {
    init {
        require(count in 1..DeliveryRetryPolicy.MAX_ATTEMPTS)
        require(manifestHash.matches(Regex("[0-9a-f]{64}")))
        require((phase==AttemptPhase.RETRY)==(notBefore!=null))
    }
}
// Single process / single controller per private workspace. Store no token or
// content in the journal. Atomic replacement, fsync file; no directory fsync.
class DeliveryAttemptJournal(private val root:File) {
    private fun file(id:UUID)=File(root,"$id.attempt")
    fun read(id:UUID):DeliveryAttempt? {
        val path=file(id)
        if(!path.exists()) return null
        require(path.length() in 1..1024)
        val fields=path.readLines()
        require(fields.size==8 && fields[0]=="1")
        return DeliveryAttempt(ApprovedFeedbackDestination(fields[1].toLong(),fields[2].toLong(),fields[3]),
            fields[4],fields[5].toInt(),AttemptPhase.valueOf(fields[6]),
            fields[7].takeUnless { it=="-" }?.let(Instant::parse))
    }
    fun write(id:UUID,attempt:DeliveryAttempt) {
        check(root.isDirectory || root.mkdirs())
        val data=listOf("1",attempt.destination.repositoryId.toString(),attempt.destination.installationId.toString(),
            attempt.destination.branch,attempt.manifestHash,attempt.count.toString(),attempt.phase.name,
            attempt.notBefore?.toString() ?: "-").joinToString("\n",postfix="\n")
        val tmp=File.createTempFile("attempt-",".tmp",root)
        try {
            FileOutputStream(tmp).use { it.write(data.toByteArray(Charsets.UTF_8)); it.fd.sync() }
            Files.move(tmp.toPath(),file(id).toPath(),StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING)
        } finally { tmp.delete() }
    }
}
sealed interface OutboxDeliveryResult {
    data object NothingPending:OutboxDeliveryResult
    data object ReviewRequired:OutboxDeliveryResult
    data class Waiting(val at:Instant):OutboxDeliveryResult
    data class Confirmed(val receipt:DeliveryReceipt):OutboxDeliveryResult
}
// Explicit caller only. No worker, network implementation, authorization UI
// or automatic scheduling is installed by this class.
class OutboxDeliveryController(private val outbox:LocalOutbox,private val journal:DeliveryAttemptJournal,
    private val approved:ApprovedFeedbackDestination,transport:PrivateFeedbackTransport,
    private val clock:()->Instant={Instant.now()}) {
    private val lock=Mutex()
    private val delivery=PrivateFeedbackDelivery(approved,transport)
    suspend fun attempt(id:UUID,expectedHash:String?=null):OutboxDeliveryResult=lock.withLock {
        require(expectedHash==null || expectedHash.matches(Regex("[0-9a-f]{64}")))
        val bundle=outbox.read(id)
        val old=journal.read(id)
        val confirmed=outbox.receipt(id)
        if(expectedHash!=null && (bundle?.manifest?.hash ?: confirmed?.manifestHash)!=expectedHash)
            return@withLock OutboxDeliveryResult.ReviewRequired
        if(confirmed!=null) {
            if(old?.destination!=approved || old.manifestHash!=confirmed.manifestHash ||
                (bundle!=null && bundle.manifest.hash!=confirmed.manifestHash))
                return@withLock OutboxDeliveryResult.ReviewRequired
            // Recover only an exact, previously persisted receipt. Never issue
            // another network request to clean up after a local interruption.
            if(bundle!=null) outbox.acknowledge(confirmed)
            return@withLock OutboxDeliveryResult.Confirmed(confirmed)
        }
        if(bundle==null) return@withLock if(old==null) OutboxDeliveryResult.NothingPending else OutboxDeliveryResult.ReviewRequired
        if(old!=null) {
            // A note cannot be retried under a different destination or manifest.
            if(old.destination!=approved || old.manifestHash!=bundle.manifest.hash)
                return@withLock OutboxDeliveryResult.ReviewRequired
            if(old.phase!=AttemptPhase.RETRY || old.count>=DeliveryRetryPolicy.MAX_ATTEMPTS)
                return@withLock OutboxDeliveryResult.ReviewRequired
            val next=checkNotNull(old.notBefore)
            if(clock().isBefore(next)) return@withLock OutboxDeliveryResult.Waiting(next)
        }
        val record=DeliveryAttempt(approved,bundle.manifest.hash,(old?.count ?: 0)+1,AttemptPhase.IN_FLIGHT)
        // Persist before any remote interaction. Cancellation, crash, or journal
        // failure leaves IN_FLIGHT; automatic recovery requires manual review.
        journal.write(id,record)
        val receipt=try { delivery.deliver(bundle) }
            catch(cancel:CancellationException) { throw cancel }
            catch(failure:Exception) {
                val decision=DeliveryRetryPolicy.afterFailure(failure,record.count,clock())
                return@withLock when(decision) {
                    is DeliveryRetryDecision.RetryAt -> {
                        journal.write(id,record.copy(phase=AttemptPhase.RETRY,notBefore=decision.at))
                        OutboxDeliveryResult.Waiting(decision.at)
                    }
                    DeliveryRetryDecision.ManualReview -> {
                        journal.write(id,record.copy(phase=AttemptPhase.REVIEW))
                        OutboxDeliveryResult.ReviewRequired
                    }
                }
            }
        // Local receipt failure is not a network retry. Pending data stays
        // recoverable and IN_FLIGHT prevents blind re-submission.
        outbox.acknowledge(receipt)
        OutboxDeliveryResult.Confirmed(receipt)
    }
}

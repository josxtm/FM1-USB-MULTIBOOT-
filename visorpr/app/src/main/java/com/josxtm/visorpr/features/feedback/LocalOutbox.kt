package com.josxtm.visorpr.features.feedback

import java.io.*
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.util.UUID

// Single immutable envelope per ID. The caller must pass a private app directory.
// No network or automatic delivery. One process owns the store.
class LocalOutbox(private val root: File) {
    private val magic = 0x56505231
    private fun file(id: UUID) = File(root,"$id.pending")
    @Synchronized fun receipt(id:UUID):DeliveryReceipt? {
        val path=File(root,"$id.receipt")
        if(!path.exists()) return null
        require(path.isFile && path.length() in 1..512)
        val fields=path.readLines()
        require(fields.size==3 && fields[0]==id.toString() &&
            fields[1].matches(Regex("[0-9a-f]{64}")) && fields[2].matches(Regex("[0-9a-f]{40,64}")))
        return DeliveryReceipt(id,fields[2],fields[1])
    }
    @Synchronized fun stage(bundle: FeedbackBundle) {
        check(root.isDirectory || root.mkdirs())
        val confirmed = receipt(bundle.id)
        if(confirmed!=null) {
            check(confirmed.manifestHash==bundle.manifest.hash) { "Previously acknowledged note differs" }
            val pending=read(bundle.id)
            check(pending==null || same(pending,bundle)) { "Pending bundle differs from receipt" }
            return
        }
        val target = file(bundle.id)
        if(target.exists()) {
            val existing = read(bundle.id) ?: error("Pending bundle missing")
            check(same(existing,bundle)) { "Existing pending bundle differs" }
            return
        }
        val tmp = File.createTempFile("stage-", ".tmp",root)
        try {
            FileOutputStream(tmp).use { stream ->
                val out = DataOutputStream(BufferedOutputStream(stream))
                out.writeInt(magic)
                out.writeUTF(bundle.id.toString())
                out.writeInt(bundle.attachments.size)
                (bundle.attachments + bundle.manifest).forEach {
                    out.writeUTF(it.path); out.writeUTF(it.hash); out.writeInt(it.size); out.write(it.bytes())
                }
                out.flush(); stream.fd.sync()
            }
            Files.move(tmp.toPath(),target.toPath(),StandardCopyOption.ATOMIC_MOVE)
        } finally { tmp.delete() }
    }
    @Synchronized fun pending(): List<UUID> = root.listFiles()?.mapNotNull {
        if(it.isFile && it.name.endsWith(".pending")) runCatching { UUID.fromString(it.name.removeSuffix(".pending")) }.getOrNull() else null
    }?.sortedBy { it.toString() } ?: emptyList()
    @Synchronized fun read(id: UUID): FeedbackBundle? {
        val source = file(id)
        if(!source.exists()) return null
        require(source.length() in 1..(21L * 1024 * 1024))
        return DataInputStream(BufferedInputStream(FileInputStream(source))).use { input ->
            require(input.readInt() == magic && input.readUTF() == id.toString())
            val count = input.readInt()
            require(count in 0..5)
            var total = 0L
            val files = (0..count).map { index ->
                val path = input.readUTF()
                val hash = input.readUTF()
                val size = input.readInt()
                require(size in 1..if(index == count) 256*1024 else 10*1024*1024)
                total += size
                require(total <= 20L*1024*1024 + 256*1024)
                val bytes = ByteArray(size).also { input.readFully(it) }
                DeliveryFile(path,bytes).also { require(it.hash == hash) }
            }
            require(input.read() == -1)
            FeedbackBundle(id,files.dropLast(1),files.last())
        }
    }
    // A verified receipt is written first, then the pending file may be removed.
    // Crash between these actions leaves a safely retryable pending envelope.
    @Synchronized fun acknowledge(receipt: DeliveryReceipt) {
        val bundle = read(receipt.noteId) ?: error("No pending note")
        require(receipt.manifestHash == bundle.manifest.hash)
        require(receipt.manifestCommit.matches(Regex("[0-9a-f]{40,64}")))
        val target = File(root,"${receipt.noteId}.receipt")
        val value = "${receipt.noteId}\n${receipt.manifestHash}\n${receipt.manifestCommit}\n"
        if(target.exists()) check(target.readText() == value)
        else {
            val tmp = File.createTempFile("receipt-", ".tmp",root)
            try {
                FileOutputStream(tmp).use { it.write(value.toByteArray(Charsets.UTF_8)); it.fd.sync() }
                Files.move(tmp.toPath(),target.toPath(),StandardCopyOption.ATOMIC_MOVE)
            } finally { tmp.delete() }
        }
        check(file(receipt.noteId).delete())
    }
    private fun same(a: FeedbackBundle,b: FeedbackBundle) =
        a.manifest.hash == b.manifest.hash && a.attachments.map { it.path to it.hash }.sortedBy { it.first } ==
            b.attachments.map { it.path to it.hash }.sortedBy { it.first }
}

package com.josxtm.visorpr.features.feedback

import android.content.Context
import android.net.Uri
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import java.io.File
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.charset.CodingErrorAction
import java.security.MessageDigest
import java.util.UUID
import com.josxtm.visorpr.core.github.RepositoryWorkspace

data class LocalAttachment(val key: String, val bytes: Long, val mime: String)
object AttachmentPolicy {
    const val MAX_FILES = 5
    const val MAX_FILE = 10L * 1024 * 1024
    const val MAX_TOTAL = 20L * 1024 * 1024
    val mimeTypes = arrayOf("image/png", "image/jpeg", "image/webp", "text/plain", "application/json", "video/mp4")
    fun extension(mime: String, data: ByteArray): String {
        fun starts(vararg signature: Int) = data.size >= signature.size &&
            signature.indices.all { (data[it].toInt() and 255) == signature[it] }
        fun asciiAt(at: Int, s: String) = data.size >= at+s.length &&
            s.indices.all { data[at+it].toInt() == s[it].code }
        require(data.isNotEmpty() && data.size.toLong() <= MAX_FILE) { "Archivo vacío o demasiado grande." }
        return when(mime) {
            "image/png" -> { require(starts(137,80,78,71,13,10,26,10)); "png" }
            "image/jpeg" -> { require(starts(255,216,255)); "jpg" }
            "image/webp" -> { require(asciiAt(0,"RIFF") && asciiAt(8,"WEBP")); "webp" }
            "video/mp4" -> { require(asciiAt(4,"ftyp")); "mp4" }
            "text/plain","application/json" -> {
                require(data.none { it == 0.toByte() })
                Charsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT)
                    .onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(data))
                if (mime == "application/json") "json" else "txt"
            }
            else -> throw IllegalArgumentException("Tipo no admitido.")
        }
    }
    fun checkBudget(existing: List<LocalAttachment>, bytes: Long) {
        require(bytes in 1..MAX_FILE) { "Máximo 10 MiB por archivo." }
        require(existing.size < MAX_FILES && existing.sumOf { it.bytes } + bytes <= MAX_TOTAL) {
            "Máximo 5 archivos y 20 MiB por anotación."
        }
    }
    fun readBounded(input: InputStream): ByteArray {
        val output = java.io.ByteArrayOutputStream()
        val buffer = ByteArray(8192)
        var total = 0L
        var emptyReads = 0
        while (true) {
            val n = input.read(buffer)
            if (n < 0) break
            if (n == 0) {
                require(++emptyReads <= 16) { "El proveedor no entrega datos." }
                continue
            }
            emptyReads = 0
            total += n
            require(total <= MAX_FILE) { "Máximo 10 MiB por archivo." }
            output.write(buffer,0,n)
        }
        return output.toByteArray()
    }
}
class LocalAttachments(private val context: Context, private val workspace: RepositoryWorkspace? = null) {
    private val keyPattern = Regex("[0-9a-f]{64}\\.(png|jpg|webp|mp4|txt|json)")
    private val types = mapOf("png" to "image/png","jpg" to "image/jpeg","webp" to "image/webp",
        "mp4" to "video/mp4","txt" to "text/plain","json" to "application/json")
    private fun dir(id: UUID): File {
        val root = if (workspace == null) "feedback-attachments"
            else "feedback-scoped/${workspace.accountId}/${workspace.repositoryId}"
        return File(context.filesDir,"$root/$id")
    }
    @Synchronized fun list(id: UUID): List<LocalAttachment> =
        dir(id).listFiles()?.filter { it.isFile && keyPattern.matches(it.name) }
            ?.map { LocalAttachment(it.name,it.length(),types.getValue(it.extension)) }?.sortedBy { it.key } ?: emptyList()

    @Synchronized fun add(id: UUID, uri: Uri): List<LocalAttachment> {
        require(uri.scheme == "content") { "Origen de archivo no admitido." }
        val mime = context.contentResolver.getType(uri) ?: throw IllegalArgumentException("Tipo desconocido.")
        require(mime in AttachmentPolicy.mimeTypes)
        val data = context.contentResolver.openInputStream(uri)?.use(AttachmentPolicy::readBounded)
            ?: throw IllegalArgumentException("Archivo no accesible.")
        return addBytes(id,mime,data)
    }
    @Synchronized fun addBytes(id: UUID, mime: String, data: ByteArray): List<LocalAttachment> {
        val ext = AttachmentPolicy.extension(mime,data)
        // Validate JSON syntax on Android, without interpreting it as instructions.
        if (ext == "json") {
            val tokener = org.json.JSONTokener(data.toString(Charsets.UTF_8))
            tokener.nextValue()
            require(tokener.nextClean() == 0.toChar())
        }
        val hash = MessageDigest.getInstance("SHA-256").digest(data).joinToString("") { "%02x".format(it.toInt() and 255) }
        val key = "$hash.$ext"
        val current = list(id)
        if (current.any { it.key == key }) return current
        AttachmentPolicy.checkBudget(current,data.size.toLong())
        val folder = dir(id)
        check(folder.isDirectory || folder.mkdirs())
        val target = File(folder,key)
        val tmp = File.createTempFile("import-", ".tmp", folder)
        try {
            tmp.outputStream().use { out -> out.write(data); out.fd.sync() }
            check(tmp.renameTo(target)) { "No se pudo guardar el archivo." }
        } finally { tmp.delete() }
        return list(id)
    }
    @Synchronized fun reviewFiles(id:UUID,keys:Set<String>):List<ManifestAttachment> {
        require(keys.size<=AttachmentPolicy.MAX_FILES && keys.all(keyPattern::matches))
        val available=list(id).associateBy { it.key }
        val selected=keys.sorted().map { key -> available[key] ?: error("Attachment missing") }
        require(selected.all { it.bytes in 1L..FeedbackEndpointPolicy.MAX_ATTACHMENT_BYTES.toLong() })
        require(selected.sumOf { it.bytes } < FeedbackEndpointPolicy.MAX_NOTE_BYTES)
        return selected.map { item ->
            val file=File(dir(id),item.key)
            val bytes=file.inputStream().use(AttachmentPolicy::readBounded)
            require(bytes.size.toLong()==item.bytes && sha256(bytes)==item.key.substringBefore('.'))
            require(AttachmentPolicy.extension(item.mime,bytes)==item.key.substringAfterLast('.'))
            ManifestAttachment(DeliveryFile("attachments/$id/${item.key}",bytes),item.mime)
        }
    }

    @Synchronized fun preview(id: UUID,key: String): Bitmap? {
        require(keyPattern.matches(key))
        if (key.substringAfterLast('.') !in setOf("png","jpg","webp")) return null
        val file = File(dir(id),key)
        if (!file.isFile || file.length() !in 1..AttachmentPolicy.MAX_FILE) return null
        val options = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(file.path,options)
        val sample = previewSample(options.outWidth,options.outHeight) ?: return null
        return BitmapFactory.decodeFile(file.path,BitmapFactory.Options().apply { inSampleSize = sample })
    }
    @Synchronized fun remove(id: UUID,key: String): List<LocalAttachment> {
        require(keyPattern.matches(key))
        val f = File(dir(id),key)
        check(!f.exists() || f.delete())
        return list(id)
    }
}

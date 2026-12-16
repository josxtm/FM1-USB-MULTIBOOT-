// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import java.io.File
import java.io.InputStream
import java.io.OutputStream
import java.util.Locale
import java.util.zip.ZipInputStream
import kotlin.math.ln

data class FirmwareResult(val name: String, val size: Long, val hash: String, val format: String,
                          val header: String, val strings: List<String>, val entropy: List<Double>,
                          val entries: List<String>, val packageIdentity: String?) {
    fun compare(old: FirmwareResult): String = when {
        old.hash == hash -> "Duplicado exacto por SHA-256"
        else -> {
            val shared = old.strings.toSet().intersect(strings.toSet()).size
            "Tamaño ${old.size} → $size B · $shared cadenas de interés compartidas · ambos SHA-256 son distintos"
        }
    }
}

object FirmwareInspector {
    fun inspect(name: String, file: File): FirmwareResult {
        require(file.length() in 1..MAX_TRANSFER)
        val header = ByteArray(32)
        val n = file.inputStream().use { it.read(header) }
        val packageIdentity = if (name.endsWith(".fwsc", true) && file.length() >= 960) {
            val identityBlock = ByteArray(960)
            file.inputStream().use { input -> java.io.DataInputStream(input).readFully(identityBlock) }
            fm1PackageIdentity(identityBlock)
        } else null
        val format = when {
            packageIdentity != null -> "FWSC · identidad de paquete observada"
            n >= 4 && header.sliceArray(0..3).contentEquals(byteArrayOf(0x50, 0x4b, 3, 4)) -> "ZIP"
            n >= 4 && header.sliceArray(0..3).contentEquals(byteArrayOf(0x7f, 0x45, 0x4c, 0x46)) -> "ELF (cabecera)"
            header[0] == ':'.code.toByte() && name.endsWith(".hex", true) -> {
                verifyIntelHex(file)
                "Intel HEX · registros y sumas válidos"
            }
            header.decodeToString(0, n).trimStart().firstOrNull() in listOf('{', '[') && name.endsWith(".json", true) -> {
                require(file.length() <= 1_048_576) { "JSON de firmware demasiado grande" }
                val raw = file.readText().trim()
                if (raw.startsWith('{')) boundedObject(raw) else boundedArray(raw)
                "JSON"
            }
            name.substringAfterLast('.').lowercase(Locale.ROOT) in setOf("c", "h", "md", "txt", "asm", "s") -> "Texto identificado por extensión"
            else -> "Binario · formato sin confirmar"
        }
        val entropy = arrayListOf<Double>()
        val strings = linkedSetOf<String>()
        val frequency = IntArray(256)
        val text = StringBuilder()
        val keywords = Regex("usb|midi|bluetooth|jieli|pi32|ac791|sysex|version|fm.?1|rgb565|framebuffer|mirror|felucca|atlatl|led|encoder|\\.zip|firmware", RegexOption.IGNORE_CASE)
        fun completeString() {
            if (text.length >= 5 && strings.size < 96 && keywords.containsMatchIn(text)) strings += text.toString()
            text.setLength(0)
        }
        val regionSize = maxOf(4096, ((file.length() + 31) / 32).toInt())
        var inRegion = 0
        fun sample() {
            val base = inRegion
            if (base == 0) return
            entropy += frequency.filter { it > 0 }.sumOf {
                val p = it.toDouble() / base
                -p * ln(p) / ln(2.0)
            }
            frequency.fill(0)
            inRegion = 0
        }
        file.inputStream().buffered().use { input ->
            val block = ByteArray(32_768)
            while (true) {
                val count = input.read(block)
                if (count < 0) break
                for (i in 0 until count) {
                    val byte = block[i].toInt() and 255
                    frequency[byte]++
                    if (++inRegion == regionSize) sample()
                    if (byte in 32..126) {
                        if (text.length < 160) text.append(byte.toChar())
                    } else completeString()
                }
            }
        }
        sample()
        completeString()
        val entries = if (format == "ZIP") inspectZip(file.inputStream()) else emptyList()
        return FirmwareResult(name.take(130), file.length(), file.inputStream().use(::sha256),
            format, header.copyOf(n).hex(), strings.toList(), entropy, entries, packageIdentity)
    }

    private fun fm1PackageIdentity(block: ByteArray): String? {
        val value = buildString {
            for (i in 0 until 20) {
                val marker = block[48 * i + 47].toInt() and 255
                if (marker != 125) append(((marker - i - 1) and 255).toChar())
            }
        }
        return value.takeIf { it.matches(Regex("FM-1_[0-9]{3,12}")) }
    }

    private fun verifyIntelHex(file: File) {
        var count = 0
        var eof = false
        file.bufferedReader().use { reader ->
            while (true) {
                // Read bounded lines to avoid an allocation proportional to a hostile line.
                val line = StringBuilder()
                var ended = false
                while (true) {
                    val c = reader.read()
                    if (c == -1) { ended = true; break }
                    if (c == 10) break
                    require(line.length < 550) { "Registro HEX demasiado largo" }
                    if (c != 13) line.append(c.toChar())
                }
                if (line.isEmpty()) { if (ended) break else continue }
                require(!eof && line[0] == ':' && line.length >= 11 && (line.length - 1) % 2 == 0)
                val record = line.substring(1).chunked(2).map { it.toInt(16) }
                require(record.size == record[0] + 5 && record.sum() and 255 == 0) { "Suma Intel HEX inválida" }
                if (record[3] == 1) {
                    require(record[0] == 0 && record[1] == 0 && record[2] == 0) { "Final Intel HEX inválido" }
                    eof = true
                }
                require(++count <= 250_000)
            }
        }
        require(eof) { "Falta el final Intel HEX" }
    }

    private fun inspectZip(input: InputStream): List<String> {
        val entries = linkedMapOf<String, Long>()
        val sink = object : OutputStream() {
            override fun write(b: Int) = Unit
            override fun write(b: ByteArray, off: Int, len: Int) = Unit
        }
        var inflated = 0L
        ZipInputStream(input.buffered()).use { z ->
            while (true) {
                val e = z.nextEntry ?: break
                require(safeEntry(e.name) && e.name !in entries && entries.size < 256) { "Entrada de firmware insegura" }
                require(inflated <= MAX_TRANSFER)
                val size = copyBounded(z, sink, minOf(MAX_TRANSFER - inflated, CAPTURE_LIMIT))
                entries[e.name] = size
                inflated += size
            }
        }
        require(entries.isNotEmpty()) { "ZIP vacío o incompleto" }
        return entries.map { "${it.key} · ${it.value} B" }
    }
}

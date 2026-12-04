// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import java.io.ByteArrayOutputStream
import java.io.File
import java.io.InputStream
import java.util.Locale

/** Imports recorded data only. A replay consumer receives observations, never a MIDI sender. */
object OfflineCapture {
    fun import(name: String, input: InputStream, sessions: File): File {
        val suffix = name.substringAfterLast('.', "").lowercase(Locale.ROOT)
        if (suffix == "zip") return SessionArchive.import(input, sessions)
        val metadata = SessionMeta.start("", "Archivo", name, -1).copy(origin = when (suffix) {
            "txt" -> "Diagnóstico FM1 SCREEN · marcas textuales"
            "json" -> "Captura importada · tiempos declarados"
            else -> "Captura binaria importada · sin reloj"
        })
        val stage = sessions.resolve(".import-${metadata.id}").apply { check(mkdir()) }
        val raw = stage.resolve("MIDI-RAW.bin")
        try {
            val description = when (suffix) {
                "bin" -> {
                    input.buffered().let { source ->
                        source.mark(4)
                        val first = prefix(source)
                        source.reset()
                        if (first.contentEquals(byteArrayOf(0x46, 0x4d, 0x41, 0x31))) {
                            raw.outputStream().use { copyBounded(source, it, CAPTURE_LIMIT) }
                            Journal.read(raw) {}
                            "Registro FMA1 con tiempos originales"
                        } else {
                            rawMidi(source, raw)
                            "Bytes MIDI sin tiempos de origen"
                        }
                    }
                }
                "syx", "midi" -> { rawMidi(input, raw); "Bytes MIDI sin tiempos de origen" }
                "json" -> { jsonMidi(input, raw); "Eventos MIDI y tiempos declarados" }
                "txt" -> { screenLog(input, raw); "Resumen textual de SCREEN, sin reconstrucción LCD" }
                else -> error("Usa ZIP, BIN, SYX, MIDI binario, JSON de captura o TXT de FM1 SCREEN")
            }
            val used = sessions.listFiles().orEmpty().filter { !it.name.startsWith('.') && it.isDirectory }
            require(used.size < 48 && used.sumOf { it.resolve("MIDI-RAW.bin").length() } + raw.length() <= 160L * 1024 * 1024) {
                "Se alcanzó el límite de almacenamiento local"
            }
            stage.resolve("SESSION.json").writeText(metadata.json().put("termination", description).toString())
            return sessions.resolve(metadata.id).also { require(stage.renameTo(it)) { "No se pudo guardar la captura" } }
        } finally {
            stage.deleteRecursively()
        }
    }

    private fun prefix(input: InputStream): ByteArray {
        val first = ByteArray(4)
        var read = 0
        while (read < first.size) {
            val n = input.read(first, read, first.size - read)
            if (n < 0) break
            read += n
        }
        return first.copyOf(read)
    }

    private fun rawMidi(input: InputStream, raw: File) {
        val source = input.buffered()
        source.mark(4)
        val first = prefix(source)
        source.reset()
        require(first.isNotEmpty() && !first.contentEquals("MThd".toByteArray())) {
            "El archivo MIDI tipo SMF requiere convertir a flujo o capturar SysEx"
        }
        JournalWriter(raw).use { writer ->
            val block = ByteArray(MAX_CHUNK)
            while (true) {
                val n = source.read(block)
                if (n < 0) break
                require(writer.append(Record(Direction.RX, 0, block.copyOf(n)))) { "Captura binaria demasiado grande" }
            }
        }
    }

    private fun text(input: InputStream, limit: Long): String {
        val out = ByteArrayOutputStream()
        copyBounded(input, out, limit)
        return out.toByteArray().decodeToString(throwOnInvalidSequence = true)
    }

    private fun jsonMidi(input: InputStream, raw: File) {
        val doc = boundedObject(text(input, 2L * 1024 * 1024))
        require(doc.getInt("schema") == 1)
        val events = doc.getJSONArray("events")
        require(events.length() in 1..20_000)
        var mostRecent = 0L
        JournalWriter(raw).use { writer ->
            for (i in 0 until events.length()) {
                val event = events.getJSONObject(i)
                val direction = Direction.valueOf(event.getString("direction"))
                require(direction == Direction.RX || direction == Direction.TX)
                val elapsed = event.getLong("nanos")
                require(elapsed in mostRecent..604_800_000_000_000L)
                mostRecent = elapsed
                val hex = event.getString("hex").filterNot(Char::isWhitespace)
                require(hex.length in 2..MAX_CHUNK * 2 && hex.length % 2 == 0)
                val bytes = ByteArray(hex.length / 2) { i -> hex.substring(i * 2, i * 2 + 2).toInt(16).toByte() }
                require(writer.append(Record(direction, elapsed, bytes)))
            }
        }
    }

    private fun screenLog(input: InputStream, raw: File) {
        val log = text(input, 3L * 1024 * 1024)
        require(log.startsWith("FM1 SCREEN v")) { "Cabecera de FM1 SCREEN ausente" }
        JournalWriter(raw).use { writer ->
            log.lineSequence().filter(String::isNotBlank).take(20_000).forEach { line ->
                writer.append(Record(Direction.MARK, 0, line.take(800).encodeToByteArray()))
            }
        }
    }
}

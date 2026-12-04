// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import com.josxtm.fm1screen.protocol.Wire
import org.json.JSONArray
import org.json.JSONObject
import java.util.Locale

data class FirmwareEntry(val id: String, val name: String, val author: String, val version: String,
                         val family: String, val evidence: String, val source: String, val limits: String,
                         val sha: String = "", val reviewed: String = "", val usb: String = "",
                         val ble: String = "", val binary: String = "") {
    fun json() = JSONObject().put("id", id).put("name", name).put("author", author).put("version", version)
        .put("family", family).put("evidence", evidence).put("source", source).put("limits", limits)
        .put("sha256", sha).put("reviewed", reviewed).put("usb", usb).put("ble", ble).put("binary", binary)

    companion object {
        fun from(o: JSONObject): FirmwareEntry {
            fun value(k: String, limit: Int = 180) = o.optString(k).trim().take(limit)
            val id = value("id", 96)
            val name = value("name")
            val sha = value("sha256", 64).lowercase(Locale.ROOT)
            require(id.matches(Regex("[a-zA-Z0-9_.-]{1,96}")) && name.isNotBlank()) { "Identidad de catálogo inválida" }
            require(sha.isEmpty() || sha.matches(Regex("[0-9a-f]{64}"))) { "SHA-256 de catálogo inválido" }
            return FirmwareEntry(id, name, value("author"), value("version"), value("family"), value("evidence"),
                value("source", 380), value("limits", 650), sha, value("reviewed"), value("usb"), value("ble"), value("binary",380))
        }
    }
}

object Catalog {
    fun read(raw: String): List<FirmwareEntry> {
        require(raw.length <= 1_000_000)
        val cleaned = raw.trim().removePrefix("\uFEFF")
        if (!cleaned.startsWith('{') && !cleaned.startsWith('[')) {
            val rows = csv(cleaned)
            require(rows.isNotEmpty() && rows.size <= 1025)
            val columns = rows.first().map { it.trim() }
            require(columns.size <= 20 && columns.toSet().size == columns.size && columns.containsAll(listOf("id", "name")))
            return rows.drop(1).map { cells ->
                require(cells.size == columns.size) { "Fila CSV de longitud incorrecta" }
                FirmwareEntry.from(JSONObject(columns.zip(cells).toMap()))
            }
        }
        val entries = if (cleaned.startsWith('[')) boundedArray(cleaned) else boundedObject(cleaned).run {
            require(getInt("schema") == 1)
            getJSONArray("firmwares")
        }
        require(entries.length() <= 1024)
        return List(entries.length()) { FirmwareEntry.from(entries.getJSONObject(it)) }
    }

    fun merge(old: List<FirmwareEntry>, newer: List<FirmwareEntry>): List<FirmwareEntry> {
        val rows = linkedMapOf<String, FirmwareEntry>()
        val hashes = mutableSetOf<String>()
        // Keep versioned research already in the catalogue. A different hash preserves a separate variant.
        for (entry in old + newer) {
            if (entry.sha.isNotBlank() && !hashes.add(entry.sha)) continue
            val identity = "${entry.id.lowercase(Locale.ROOT)}|${entry.version.lowercase(Locale.ROOT)}"
            val key = if (entry.sha.isBlank()) identity else "$identity|${entry.sha}"
            val noHash = rows[identity]
            val variant = rows.keys.any { it.startsWith("$identity|") }
            if (entry.sha.isBlank() && variant) continue
            if (entry.sha.isNotBlank() && noHash != null) {
                rows.remove(identity)
                rows.putIfAbsent(key, noHash.copy(sha = entry.sha))
            } else rows.putIfAbsent(key, entry)
            require(rows.size <= 1024)
        }
        return rows.values.sortedWith(compareBy(FirmwareEntry::name, FirmwareEntry::version))
    }

    fun json(rows: List<FirmwareEntry>): String = JSONObject().put("schema", 1)
        .put("firmwares", JSONArray(rows.map(FirmwareEntry::json))).toString(2)

    private fun csv(input: String): List<List<String>> {
        val rows = mutableListOf<List<String>>()
        var row = mutableListOf<String>()
        val field = StringBuilder()
        var quoted = false
        var closed = false
        var i = 0
        fun cell() {
            row += field.toString()
            field.setLength(0)
            closed = false
            require(row.size <= 20)
        }
        fun end() {
            cell()
            if (row.any(String::isNotBlank)) rows += row
            row = mutableListOf()
            require(rows.size <= 1025)
        }
        while (i < input.length) {
            val c = input[i++]
            if (quoted) {
                if (c == '"') {
                    if (input.getOrNull(i) == '"') { field.append('"'); i++ }
                    else { quoted = false; closed = true }
                } else field.append(c)
            } else when (c) {
                '"' -> { require(field.isEmpty() && !closed); quoted = true }
                ',' -> cell()
                '\n' -> end()
                '\r' -> if (input.getOrNull(i) != '\n') end()
                else -> { require(!closed); field.append(c) }
            }
            require(field.length <= 4096)
        }
        require(!quoted)
        end()
        return rows
    }
}

fun screenProfile(entry: FirmwareEntry?, wire: Wire, identity: String?, origin: String = "captura"): JSONObject {
    require(wire != Wire.AUTO)
    fun clean(value: String?, limit: Int, fallback: String) =
        value.orEmpty().filterNot(Char::isISOControl).trim().take(limit).ifBlank { fallback }
    val name = clean(entry?.name, 40, "FM1 observado")
    val id = entry?.id?.lowercase(Locale.ROOT)?.replace(Regex("[^a-z0-9-]"), "-")?.trim('-')?.take(32)?.takeIf(String::isNotBlank) ?: "observado"
    return JSONObject().put("schema", 1).put("id", "analizer-$id").put("name", name)
        .put("version", clean(entry?.version, 64, "desconocida")).put("protocol", wire.name)
        .put("resolution", JSONArray(listOf(240, 240))).put("pixels", "RGB565")
        .put("deviceNames", JSONArray())
        .put("pads", JSONArray(List(27) { JSONObject.NULL })).put("buttons", JSONArray(List(14) { JSONObject.NULL }))
        .put("knobs", JSONArray(List(8) { JSONObject.NULL }))
        .put("evidence", clean("Experimental · $origin · LCD ${wire.title} · ${identity ?: "identidad desconocida"}", 100, "Experimental"))
        .put("source", clean(entry?.source, 300, "Registro FM1 ANALIZER"))
        .put("limits", "Perfil experimental. Sin mapeos físicos ni autorización TX.")
}

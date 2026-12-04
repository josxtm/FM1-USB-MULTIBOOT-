// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import com.josxtm.fm1screen.protocol.Wire
import org.json.JSONArray
import org.json.JSONObject

enum class KnowledgeTopic(val asset: String, val root: String, val heading: String) {
    LINEAGE("firmware-lineage.json", "relations", "Genealogía"),
    PROTOCOLS("protocol-registry.json", "protocols", "Protocolos"),
    COMPATIBILITY("compatibility-matrix.json", "firmwares", "Compatibilidad"),
}

data class KnowledgeItem(val title: String, val status: String, val scope: String, val detail: String, val url: String)

fun knowledge(topic: KnowledgeTopic, raw: String): List<KnowledgeItem> {
    require(raw.length in 2..500_000)
    val doc = boundedObject(raw)
    require(doc.getInt("schema") == 1)
    val rows = doc.getJSONArray(topic.root)
    require(rows.length() in 1..1000)
    return List(rows.length()) { i ->
        val row = rows.getJSONObject(i)
        fun get(name: String) = if (row.isNull(name)) "" else row.optString(name)
        val scope = when (topic) {
            KnowledgeTopic.LINEAGE -> listOf(get("codeFamily"), get("relation"), get("parent"))
            KnowledgeTopic.PROTOCOLS -> listOf(get("id"), get("transport"), get("compression"))
            KnowledgeTopic.COMPATIBILITY -> listOf(get("version"), get("protocol"), get("scope"))
        }.filter(String::isNotBlank).joinToString(" · ")
        KnowledgeItem(get("name"), get("status"), scope, get("detail"), get("url"))
    }
}

fun discoveryProfile(entry: FirmwareEntry?, wire: Wire, source: SessionMeta?, lcd: LcdStatus, identity: String?): JSONObject {
    require(wire != Wire.AUTO && lcd.patches > 0)
    val protocol = when (wire) {
        Wire.BIG1 -> "P01"
        Wire.BIG2 -> "P02"
        Wire.BASE -> "P03"
        Wire.AUTO -> error("Se requiere un protocolo observado")
    }
    val origin = source?.origin ?: "desconocido"
    val atlatlInfoMatches = wire == Wire.BIG1 && identity.equals("FELUCCA V1.2.5", true) &&
        source?.transport == "USB MIDI" && origin == "instrumento"
    return JSONObject()
        .put("schema", 1)
        .put("format", "fm1-discovery-evidence")
        .put("firmwareDeclared", entry?.name.orEmpty())
        .put("versionDeclared", entry?.version.orEmpty())
        .put("identityReported", identity ?: JSONObject.NULL)
        .put("protocol", protocol)
        .put("transport", source?.transport.orEmpty())
        .put("resolution", JSONArray(listOf(240, 240)))
        .put("pixels", "RGB565")
        .put("compression", when (wire) {
            Wire.BIG1 -> "fila-rle-rgb565-7bit"
            Wire.BIG2 -> "rectángulo-rle-caché-rgb565"
            Wire.BASE -> "rectángulo-rle-caché-y-relleno-rgb565"
            Wire.AUTO -> error("Se requiere un protocolo observado")
        })
        .put("receivedBlocks", lcd.patches)
        .put("coveredPixels", lcd.coverage)
        .put("source", origin)
        .put("session", source?.id.orEmpty())
        .put("review", "observación · requiere revisión antes de integración")
        .put("allowsTx", false)
        .put("policyReference", if (atlatlInfoMatches) "atlatl-v125-v1" else JSONObject.NULL)
}

fun knowledgeCsv(items: List<KnowledgeItem>): String = buildString {
    fun fixed(value: String) = "\""+ (if (value.trimStart().firstOrNull() in "=+-@".toList()) "'" else "") +
        value.replace("\"", "\"\"") + "\""
    appendLine("firmware,status,scope,detail,source")
    items.forEach { item ->
        appendLine(listOf(item.title, item.status, item.scope, item.detail, item.url).joinToString(",", transform = ::fixed))
    }
}

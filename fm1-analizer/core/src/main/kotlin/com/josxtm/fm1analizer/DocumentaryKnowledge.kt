package com.josxtm.fm1analizer

import org.json.JSONObject
import java.net.URI

/** Documentary references only: deliberately not a FirmwareEntry or protocol profile. */
data class DocumentaryReference(
    val name: String, val version: String, val module: String,
    val source: String, val verification: String, val batch: String, val date: String
)

object DocumentaryKnowledge {
    fun read(raw: String): List<DocumentaryReference> {
        require(raw.length <= 2_000_000)
        val root = JSONObject(raw)
        require(root.getInt("schema") == 1)
        require(root.getString("origin") == "FM1 analyzer-index.json")
        require(root.get("allowsTx") == false)
        require(root.getString("sourceSha256").matches(Regex("[0-9a-f]{64}")))
        require(root.getJSONArray("conflicts").length() == 0)
        val entries = root.getJSONArray("entries")
        require(entries.length() <= 4096)
        return List(entries.length()) { i ->
            val row = entries.getJSONObject(i)
            require(row.get("allowsTx") == false && row.get("physicalVerified") == false)
            val targets = row.getJSONArray("targets")
            require((0 until targets.length()).any { targets.getString(it) in setOf("analyzer", "shared") })
            val source = row.getString("source")
            val uri = URI(source)
            require(uri.scheme in setOf("http", "https") && !uri.host.isNullOrBlank())
            DocumentaryReference(row.getString("name"), row.optString("version", ""),
                row.getString("module"), source, row.getString("verificationStatus"),
                row.getString("batch"), row.getString("date"))
        }
    }
}

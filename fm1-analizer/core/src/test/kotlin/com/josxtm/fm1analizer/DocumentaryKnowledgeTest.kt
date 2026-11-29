package com.josxtm.fm1analizer

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class DocumentaryKnowledgeTest {
    private fun fixture(): JSONObject {
        val row = JSONObject().put("name", "Synthetic").put("version", "1")
            .put("module", "connectivity.wifi").put("source", "https://example.org/manual")
            .put("verificationStatus", "hypothesis").put("batch", "synthetic.json")
            .put("date", "2026-11-29").put("allowsTx", false).put("physicalVerified", false)
            .put("targets", JSONArray(listOf("analyzer")))
        return JSONObject().put("schema", 1).put("origin", "FM1 analyzer-index.json")
            .put("sourceSha256", "a".repeat(64)).put("allowsTx", false)
            .put("conflicts", JSONArray()).put("entries", JSONArray().put(row))
    }

    private fun reject(change: (JSONObject) -> Unit) {
        val root = fixture()
        change(root)
        try {
            DocumentaryKnowledge.read(root.toString())
            fail("Invalid documentary index accepted")
        } catch (expected: IllegalArgumentException) {
            // Expected rejection.
        }
    }

    @Test fun readsDocumentaryReference() {
        val row = DocumentaryKnowledge.read(fixture().toString()).single()
        assertEquals("Synthetic", row.name)
        assertEquals("hypothesis", row.verification)
        assertEquals("https://example.org/manual", row.source)
    }

    @Test fun rejectsRootAndRowTx() {
        reject { it.put("allowsTx", true) }
        reject { it.getJSONArray("entries").getJSONObject(0).put("allowsTx", true) }
    }

    @Test fun rejectsPhysicalCertification() {
        reject { it.getJSONArray("entries").getJSONObject(0).put("physicalVerified", true) }
    }

    @Test fun rejectsWrongRouteAndSource() {
        reject { it.getJSONArray("entries").getJSONObject(0).put("targets", JSONArray(listOf("practice"))) }
        reject { it.getJSONArray("entries").getJSONObject(0).put("source", "file:///tmp/manual") }
    }

    @Test fun rejectsConflictsAndInvalidDigest() {
        reject { it.put("conflicts", JSONArray().put(JSONObject())) }
        reject { it.put("sourceSha256", "invalid") }
    }
}

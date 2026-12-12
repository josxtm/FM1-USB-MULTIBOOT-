package com.josxtm.fm1screen

import com.josxtm.fm1compatibility.ApiHttpError
import com.josxtm.fm1compatibility.ApiRejected
import com.josxtm.fm1compatibility.CompatibilityData
import com.josxtm.fm1compatibility.SheetsTransport
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import java.io.ByteArrayOutputStream
import java.net.SocketTimeoutException
import java.net.URL
import javax.net.ssl.HttpsURLConnection

class SheetsTransportTest {
    private val row = listOf("640caf0e-111f-4136-910a-644a1829efdc", "2026-11-28T19:00:00Z",
        "test", "01.02", "29", "partial", "BIG SCREEN", "USB", "23.5", "pass", "fail", "pending", "Señal Ñ")
    private val key = "fixture-only"
    private val redirect = "https://script.googleusercontent.com/macros/echo?fixture=1"

    @Test fun googleRedirectOnlyReceivesGetAndUuidIsStable() {
        val requests = mutableListOf<Reply>()
        val client = SheetsTransport(open = { url ->
            val response = if (url.host == "script.google.com") Reply(url, 302, location = redirect)
            else Reply(url, 200, JSONObject().put("ok", true).put("id", row[0]).put("duplicado", true).toString())
            requests += response
            response
        }) { key }
        repeat(2) { assertTrue(client.publish("SCREEN", row)) }
        val first = JSONObject(requests[0].out.toString("UTF-8"))
        assertEquals(key, first.getString("key"))
        assertEquals(1, first.getInt("schemaVersion"))
        assertEquals("SCREEN", first.getString("source"))
        assertEquals(row, CompatibilityData.cells(first.getJSONArray("row")))
        assertEquals(requests[0].out.toString("UTF-8"), requests[2].out.toString("UTF-8"))
        assertEquals("GET", requests[1].requestMethod)
        assertEquals(0, requests[1].out.size())
    }

    @Test fun postRejectsRedirectsThatCouldForwardOrMisuseTheSecret() {
        for ((status, destination) in listOf(
            302 to "https://script.google.com.example/macros/echo",
            302 to "http://script.googleusercontent.com/macros/echo",
            302 to "https://script.googleusercontent.com:444/macros/echo",
            302 to "https://test@script.googleusercontent.com/macros/echo",
            302 to "https://script.google.com/macros/other",
            307 to redirect,
        )) {
            var calls = 0
            val client = SheetsTransport(open = { calls++; Reply(it, status, location = destination) }) { key }
            assertThrows(IllegalArgumentException::class.java) { client.publish("SCREEN", row) }
            assertEquals(1, calls)
        }
    }

    @Test fun reportsHttpNetworkAndApplicationErrors() {
        val denied = SheetsTransport(open = { Reply(it, 200, """{"ok":false,"error":"internal"}""") }) { key }
        assertThrows(ApiRejected::class.java) { denied.publish("SCREEN", row) }
        val unavailable = SheetsTransport(open = { Reply(it, 503) }) { key }
        assertEquals(503, assertThrows(ApiHttpError::class.java) { unavailable.read() }.status)
        val timeout = SheetsTransport(open = { throw SocketTimeoutException() }) { key }
        assertThrows(SocketTimeoutException::class.java) { timeout.read() }
    }

    @Test fun checksCatalogSchemaAndPreservesNumericAndTextCells() {
        val fixture = checkNotNull(javaClass.getResource("/fm1-compatibility-seed.json")).readText()
        val data = JSONObject(fixture)
        val response = JSONObject().put("ok", true).put("schemaVersion", 1).put("datos", data)
        val numberRow = JSONArray(row).put(4, 29).put(8, 23.5)
        data.getJSONArray("SCREEN").put(numberRow).put(numberRow)
        val client = SheetsTransport(open = { Reply(it, 200, response.toString()) }) { null }
        val decoded = CompatibilityData.parse(client.read())
        assertEquals(15, decoded.catalog.size)
        assertEquals(listOf(row), decoded.screen)
        response.put("schemaVersion", 2)
        assertThrows(IllegalArgumentException::class.java) { client.read() }
    }

    @Test fun validatesBothRowWidthsAndPublicContract() {
        val analyzer = listOf(row[0], row[1], "test", "01.02", "29", "familia", "padre", "USB",
            "investigating", "Hallazgo de ensayo")
        CompatibilityData.validateRow("ANALIZER", analyzer)
        assertThrows(IllegalArgumentException::class.java) { CompatibilityData.validateRow("SCREEN", analyzer) }
        assertThrows(IllegalArgumentException::class.java) {
            CompatibilityData.validateRow("SCREEN", row.toMutableList().apply { set(12, " =1+1") })
        }
    }

    private class Reply(url: URL, private val status: Int, private val text: String = "",
                        private val location: String? = null) : HttpsURLConnection(url) {
        val out = ByteArrayOutputStream()
        override fun disconnect() = Unit
        override fun usingProxy() = false
        override fun connect() = Unit
        override fun getCipherSuite() = ""
        override fun getLocalCertificates() = null
        override fun getServerCertificates() = emptyArray<java.security.cert.Certificate>()
        override fun getResponseCode() = status
        override fun getHeaderField(name: String) = if (name == "Location") location else null
        override fun getOutputStream() = out
        override fun getInputStream() = text.byteInputStream()
    }
}

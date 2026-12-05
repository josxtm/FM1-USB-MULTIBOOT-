package com.josxtm.fm1compatibility

import org.json.JSONObject
import org.json.JSONArray
import java.io.IOException
import java.net.URI
import java.net.URL
import javax.net.ssl.HttpsURLConnection

class ApiHttpError(val status: Int) : IOException("HTTP $status")
class ApiRejected : Exception("El servidor rechazó la solicitud. Revisa la clave y los datos.")

/** Blocking transport. Call exclusively on a dedicated IO worker. */
class SheetsTransport(
    private val open: (URL) -> HttpsURLConnection = { it.openConnection() as HttpsURLConnection },
    private val key: () -> String?,
) {
    private fun request(payload: JSONObject? = null): JSONObject {
        var url = URL(ENDPOINT)
        var body = payload
        repeat(5) {
            val connection = open(url)
            try {
                connection.instanceFollowRedirects = false
                connection.connectTimeout = 8_000
                connection.readTimeout = 12_000
                connection.requestMethod = if (body == null) "GET" else "POST"
                connection.setRequestProperty("Accept", "application/json")
                body?.let { data ->
                    connection.doOutput = true
                    connection.setRequestProperty("Content-Type", "application/json; charset=UTF-8")
                    connection.outputStream.use { it.write(data.toString().toByteArray(Charsets.UTF_8)) }
                }
                when (val status = connection.responseCode) {
                    301, 302, 303, 307, 308 -> {
                        val next = destination(url, connection.getHeaderField("Location"))
                        if (body != null) require(status in 301..303 &&
                            next.host == "script.googleusercontent.com") { "Redirección POST inesperada" }
                        url = next
                        body = null
                    }
                    in 200..299 -> {
                        val text = connection.inputStream.bufferedReader(Charsets.UTF_8).use { reader ->
                            val buffer = CharArray(8192)
                            val output = StringBuilder()
                            while (true) {
                                val count = reader.read(buffer)
                                if (count < 0) break
                                if (output.length + count > 2_000_000) error("Respuesta demasiado grande")
                                output.append(buffer, 0, count)
                            }
                            output.toString()
                        }
                        val result = JSONObject(text)
                        if (result.opt("ok") != true) throw ApiRejected()
                        return result
                    }
                    else -> throw ApiHttpError(status)
                }
            } finally {
                connection.disconnect()
            }
        }
        error("Demasiadas redirecciones")
    }

    fun read(): JSONObject {
        val response = request()
        require(response.get("schemaVersion") == 1)
        return response.getJSONObject("datos").also { CompatibilityData.parse(it) }
    }

    /** Preserve the same UUID and exact row on every retry. */
    fun publish(source: String, row: List<String>): Boolean {
        CompatibilityData.validateRow(source, row)
        val secret = key()?.takeIf { it.isNotBlank() } ?: error("Configura la clave de la API")
        val response = request(JSONObject().put("key", secret).put("schemaVersion", 1)
            .put("source", source).put("row", JSONArray(row)))
        require(response.getString("id") == row[0])
        return response.optBoolean("duplicado")
    }

    companion object {
        private const val ENDPOINT =
            "https://script.google.com/macros/s/AKfycbyzrsOneoJNl4GJukz1Oozj_PDB88Z7EYVybSkB9F2osZiOPhqy1LtXIAHn7rgN6J5VzA/exec"

        internal fun destination(current: URL, location: String?): URL {
            val next = current.toURI().resolve(URI(requireNotNull(location)))
            require(next.scheme == "https" && next.userInfo == null && next.port in setOf(-1, 443) &&
                next.fragment == null && next.host in setOf("script.google.com", "script.googleusercontent.com"))
            require(next.host != "script.googleusercontent.com" || next.path == "/macros/echo")
            return next.toURL()
        }
    }
}

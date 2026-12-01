package com.josxtm.visorpr.core.github

import java.net.URL
import java.net.URLEncoder
import javax.net.ssl.HttpsURLConnection
import org.json.JSONObject
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class DeviceGrant(val deviceCode: String,val userCode: String,val expiresSeconds: Long,val intervalSeconds: Long) {
    init { require(deviceCode.isNotBlank() && userCode.isNotBlank())
        require(expiresSeconds in 1..3600 && intervalSeconds in 1..300) }
    override fun toString() = "DeviceGrant(redacted)"
}
class UserAccessToken(val value: String,val expiresSeconds: Long?) {
    init { require(value.isNotBlank()); require(expiresSeconds == null || expiresSeconds in 1..31536000) }
    override fun toString() = "UserAccessToken(redacted)"
}
sealed interface DevicePoll {
    data object Pending : DevicePoll
    data object SlowDown : DevicePoll
    data object Expired : DevicePoll
    data object Denied : DevicePoll
    data class Authorized(val token: UserAccessToken) : DevicePoll
}
interface DeviceAuthorization {
    suspend fun begin(clientId: String): DeviceGrant
    suspend fun poll(clientId: String,grant: DeviceGrant): DevicePoll
}
fun validClientId(value: String) = value.matches(Regex("[A-Za-z0-9_]{10,100}"))
fun nextPollInterval(current: Long, outcome: DevicePoll): Long {
    require(current > 0)
    return if(outcome == DevicePoll.SlowDown) Math.addExact(current,5) else current
}
class GitHubDeviceAuthorization : DeviceAuthorization {
    private suspend fun post(path: String,fields: Map<String,String>): JSONObject = withContext(Dispatchers.IO) {
        require(path in setOf("/login/device/code","/login/oauth/access_token"))
        val connection = URL("https://github.com" + path).openConnection() as HttpsURLConnection
        try {
            connection.requestMethod="POST"
            connection.instanceFollowRedirects=false
            connection.connectTimeout=15000
            connection.readTimeout=15000
            connection.doOutput=true
            connection.setRequestProperty("Accept","application/json")
            connection.setRequestProperty("Content-Type","application/x-www-form-urlencoded")
            val payload=fields.entries.joinToString("&") { (k,v) ->
                URLEncoder.encode(k,"UTF-8")+"="+URLEncoder.encode(v,"UTF-8")
            }.toByteArray(Charsets.UTF_8)
            connection.setFixedLengthStreamingMode(payload.size)
            connection.outputStream.use { it.write(payload) }
            val status=connection.responseCode
            if(status != 200 && status != 400) throw GitHubReadFailure(status)
            val input=if(status==200) connection.inputStream else connection.errorStream ?: error("Authorization rejected")
            val bytes=input.use {
                val out=java.io.ByteArrayOutputStream()
                val buffer=ByteArray(4096)
                while(true) {
                    val count=it.read(buffer)
                    if(count<0) break
                    require(out.size()+count<=65536)
                    out.write(buffer,0,count)
                }
                out.toByteArray()
            }
            JSONObject(bytes.toString(Charsets.UTF_8))
        } finally { connection.disconnect() }
    }
    override suspend fun begin(clientId: String): DeviceGrant {
        require(validClientId(clientId))
        val r=post("/login/device/code",mapOf("client_id" to clientId))
        check(!r.has("error")) { "Device authorization unavailable" }
        require(r.getString("verification_uri") == "https://github.com/login/device")
        return DeviceGrant(r.getString("device_code"),r.getString("user_code"),r.getLong("expires_in"),r.getLong("interval"))
    }
    override suspend fun poll(clientId: String,grant: DeviceGrant): DevicePoll {
        require(validClientId(clientId))
        val r=post("/login/oauth/access_token",mapOf("client_id" to clientId,"device_code" to grant.deviceCode,
            "grant_type" to "urn:ietf:params:oauth:grant-type:device_code"))
        return decodeDevicePoll(r)
    }
}
fun decodeDevicePoll(r: JSONObject): DevicePoll = when(r.optString("error","")) {
    "authorization_pending" -> DevicePoll.Pending
    "slow_down" -> DevicePoll.SlowDown
    "expired_token" -> DevicePoll.Expired
    "access_denied" -> DevicePoll.Denied
    "" -> {
        require(r.optString("token_type").equals("bearer",true))
        DevicePoll.Authorized(UserAccessToken(r.getString("access_token"),if(r.has("expires_in")) r.getLong("expires_in") else null))
    }
    else -> error("GitHub device authorization rejected")
}

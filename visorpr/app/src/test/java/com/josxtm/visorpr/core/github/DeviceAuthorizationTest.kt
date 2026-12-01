package com.josxtm.visorpr.core.github

import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class DeviceAuthorizationTest {
    @Test fun publicClientIdValidation() {
        assertTrue(validClientId("Iv1_Example123"))
        assertFalse(validClientId("https://other.example"))
    }
    @Test fun pendingDoesNotIncreaseInterval() {
        assertEquals(5L,nextPollInterval(5,decodeDevicePoll(JSONObject("""{"error":"authorization_pending"}"""))))
    }
    @Test fun slowDownAddsFiveSeconds() {
        assertEquals(10L,nextPollInterval(5,decodeDevicePoll(JSONObject("""{"error":"slow_down"}"""))))
    }
    @Test fun deniedAndExpiredAreTerminal() {
        assertEquals(DevicePoll.Denied,decodeDevicePoll(JSONObject("""{"error":"access_denied"}""")))
        assertEquals(DevicePoll.Expired,decodeDevicePoll(JSONObject("""{"error":"expired_token"}""")))
    }
    @Test fun tokenDoesNotAppearInDebugString() {
        val response=decodeDevicePoll(JSONObject("""{"access_token":"fixture-secret","token_type":"bearer","expires_in":3600}"""))
        assertTrue(response is DevicePoll.Authorized)
        assertFalse(response.toString().contains("fixture-secret"))
    }
    @Test(expected=IllegalArgumentException::class) fun nonBearerRejected() {
        decodeDevicePoll(JSONObject("""{"access_token":"fixture-secret","token_type":"other"}"""))
    }
}

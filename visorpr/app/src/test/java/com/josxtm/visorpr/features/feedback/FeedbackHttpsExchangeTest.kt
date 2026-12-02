package com.josxtm.visorpr.features.feedback

import java.io.ByteArrayInputStream
import java.time.Instant
import java.util.UUID
import java.util.Base64
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class FeedbackHttpsExchangeTest {
    private val binding=FeedbackAppBinding(ApprovedFeedbackDestination(10,20,"main"),30,40,50)
    private val note=UUID.randomUUID()
    private val policy=FeedbackHttpPolicy(binding,note)
    private val prefix="/repos/josxtm/VisorPR-feedback"
    private val path="$prefix/contents/notes/$note.json"
    private val token="ghu_"+"x".repeat(36)
    private fun body(bytes:ByteArray)=JSONObject().put("message","Add VisorPR feedback file")
        .put("branch","main").put("content",Base64.getEncoder().encodeToString(bytes))
    @Test fun onlyExactReadsAndPinnedContentAreAllowed() {
        assertTrue(policy.getAllowed("/user"))
        assertTrue(policy.getAllowed("/user/installations/20/repositories?per_page=100&page=1"))
        assertTrue(policy.getAllowed("$prefix/git/ref/heads/main"))
        assertTrue(policy.getAllowed("$path?ref="+"a".repeat(40)))
        listOf(path,"$path?ref=main","$path?ref="+"a".repeat(40)+"&other=1",
            "/user/installations/21/repositories?per_page=100&page=1",
            "$prefix/git/ref/heads/other","https://api.github.com$path",
            "$prefix/contents/notes/${UUID.randomUUID()}.json?ref="+"a".repeat(40)).forEach {
            assertFalse(policy.getAllowed(it))
        }
    }
    @Test fun createOnlyPayloadIsRebuiltFromAllowedFields() {
        val bytes="fixture".toByteArray()
        val result=JSONObject(String(policy.validateCreate(path,body(bytes).toString()),Charsets.UTF_8))
        assertEquals(setOf("message","branch","content"),result.keys().asSequence().toSet())
        assertArrayEquals(bytes,Base64.getDecoder().decode(result.getString("content")))
    }
    @Test fun rejectsUpdateOrWrongBranchOrOtherRepo() {
        assertTrue(runCatching { policy.validateCreate(path,body(byteArrayOf(1)).put("sha","a".repeat(40)).toString()) }.isFailure)
        assertTrue(runCatching { policy.validateCreate(path,body(byteArrayOf(1)).put("branch","other").toString()) }.isFailure)
        assertTrue(runCatching { policy.validateCreate(path.replace("VisorPR-feedback","FM1-USB-MULTIBOOT-"),body(byteArrayOf(1)).toString()) }.isFailure)
    }
    @Test fun attachmentNameMustMatchBytesAndSizeIsBounded() {
        val bytes=byteArrayOf(1,2,3)
        val good="$prefix/contents/attachments/$note/${sha256(bytes)}.txt"
        policy.validateCreate(good,body(bytes).toString())
        assertTrue(runCatching { policy.validateCreate(good,body(byteArrayOf(4)).toString()) }.isFailure)
        assertTrue(runCatching { policy.validateCreate(path,body(ByteArray(FeedbackEndpointPolicy.MAX_MANIFEST_BYTES+1)).toString()) }.isFailure)
    }
    @Test fun expiredOrRevokedLeaseCannotSupplyCredential() {
        var time=100L
        val lease=FeedbackWriteLease(binding,token,2){time}
        assertEquals(token,lease.credential())
        assertFalse(lease.toString().contains(token))
        time=2100L
        assertTrue(runCatching { lease.credential() }.isFailure)
        val revoked=FeedbackWriteLease(binding,token,10){time}
        revoked.revoke()
        assertTrue(runCatching { revoked.credential() }.isFailure)
        assertTrue(runCatching { FeedbackWriteLease(binding,"ghp_"+"x".repeat(36),10){time} }.isFailure)
    }
    @Test fun serverLimitsAreHonoredWithoutUnsafeFallback() {
        val now=Instant.ofEpochSecond(1000)
        assertEquals(60L,feedbackRetryAfter(429,null,null,null,now))
        assertEquals(121L,feedbackRetryAfter(429,"10","0","1120",now))
        assertEquals(90L,feedbackRetryAfter(503,"90",null,null,now))
        assertEquals(Long.MAX_VALUE,feedbackRetryAfter(429,"bad",null,null,now))
        assertEquals(Long.MAX_VALUE,feedbackRetryAfter(429,null,"0",null,now))
        assertNull(feedbackRetryAfter(200,"90",null,null,now))
    }
    @Test fun responseLimitAndUtf8AreChecked() {
        assertEquals("valid",readFeedbackBody(ByteArrayInputStream("valid".toByteArray()),5))
        assertTrue(runCatching { readFeedbackBody(ByteArrayInputStream(ByteArray(6)),5) }.isFailure)
        assertTrue(runCatching { readFeedbackBody(ByteArrayInputStream(byteArrayOf(0xc3.toByte(),0x28)),5) }.isFailure)
    }
}

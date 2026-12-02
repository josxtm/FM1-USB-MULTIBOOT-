package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.github.UserAccessToken
import org.junit.Assert.*
import org.junit.Test

class FeedbackAuthorizationTest {
    private val reader=FeedbackReaderIdentity(1,2,3,"Iv1_reader123")
    private val config=FeedbackAuthorizationConfig("Iv1_writer123",4,5,6,"main")
    private val token="ghu_"+"x".repeat(36)
    @Test fun bindingUsesObservedReaderAccountAndDistinctApp() {
        val binding=config.binding(reader)
        assertEquals(1L,binding.accountId)
        assertEquals(3L,binding.readerAppId)
        assertEquals(4L,binding.feedbackAppId)
        assertEquals(ApprovedFeedbackDestination(5,6,"main"),binding.destination)
    }
    @Test fun refusesSameClientOrApp() {
        assertTrue(runCatching { config.copy(clientId=reader.clientId).binding(reader) }.isFailure)
        assertTrue(runCatching { config.copy(appId=reader.appId).binding(reader) }.isFailure)
    }
    @Test fun requiresExpiringWriterToken() {
        assertTrue(runCatching { feedbackLease(reader,config,UserAccessToken(token,null)){0L} }.isFailure)
        assertTrue(runCatching { feedbackLease(reader,config,UserAccessToken(token,28801)){0L} }.isFailure)
        assertTrue(runCatching { feedbackLease(reader,config,UserAccessToken("ghp_"+"x".repeat(36),60)){0L} }.isFailure)
    }
    @Test fun leaseExpiresAndNeverAppearsInState() {
        var time=0L
        val lease=feedbackLease(reader,config,UserAccessToken(token,60)){time}
        assertEquals(token,lease.credential())
        time=60000L
        assertTrue(runCatching { lease.credential() }.isFailure)
        assertFalse(FeedbackAuthorizationState().toString().contains(token))
    }
}

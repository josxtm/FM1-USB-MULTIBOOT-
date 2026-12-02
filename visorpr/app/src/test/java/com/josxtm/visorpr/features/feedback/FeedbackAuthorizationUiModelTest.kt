package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.core.github.GitHubAccount
import com.josxtm.visorpr.features.repositories.RepositoryAccessState
import org.junit.Assert.*
import org.junit.Test

class FeedbackAuthorizationUiModelTest {
    private val state=RepositoryAccessState(connected=true,account=GitHubAccount(1,"owner"),sessionId=2,
        readerAppId=3,readerClientId="Iv1_reader123")
    private val identity=feedbackReaderIdentity(state)!!
    @Test fun readerIdentityRequiresVerifiedAccountSessionAndApp() {
        assertEquals(FeedbackReaderIdentity(1,2,3,"Iv1_reader123"),identity)
        listOf(state.copy(connected=false),state.copy(account=null),state.copy(sessionId=null),
            state.copy(readerAppId=null),state.copy(readerClientId=null)).forEach { assertNull(feedbackReaderIdentity(it)) }
    }
    @Test fun readerSessionOrAccountChangeProducesDistinctIdentity() {
        assertNotEquals(identity,feedbackReaderIdentity(state.copy(sessionId=5)))
        assertNotEquals(identity,feedbackReaderIdentity(state.copy(account=GitHubAccount(8,"other"))))
    }
    @Test fun explicitOwnerConfirmationIsRequired() {
        assertNull(parseFeedbackConfig(identity,"Iv1_writer123","4","5","6","main",false))
        assertEquals(FeedbackAuthorizationConfig("Iv1_writer123",4,5,6,"main"),
            parseFeedbackConfig(identity," Iv1_writer123 ","4","5","6"," main ",true))
    }
    @Test fun sharedAppInvalidIdsAndBranchRejected() {
        assertNull(parseFeedbackConfig(identity,"Iv1_reader123","4","5","6","main",true))
        assertNull(parseFeedbackConfig(identity,"Iv1_writer123","3","5","6","main",true))
        assertNull(parseFeedbackConfig(identity,"Iv1_writer123","4","0","6","main",true))
        assertNull(parseFeedbackConfig(identity,"Iv1_writer123","4","5","6","../main",true))
    }
}

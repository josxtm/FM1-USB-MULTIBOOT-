package com.josxtm.visorpr.features.feedback

import com.josxtm.visorpr.features.repositories.RepositoryAccessState
import com.josxtm.visorpr.core.github.validClientId

/** Return no identity when the independent reader session is unavailable.
 * Directory refresh may retain the same authenticated session; account or
 * application identity changes invalidate the writer. */
fun feedbackReaderIdentity(state:RepositoryAccessState):FeedbackReaderIdentity? {
    if(!state.connected) return null
    val account=state.account ?: return null
    val session=state.sessionId ?: return null
    val app=state.readerAppId ?: return null
    val client=state.readerClientId ?: return null
    return runCatching { FeedbackReaderIdentity(account.id,session,app,client) }.getOrNull()
}
internal fun parseFeedbackConfig(reader:FeedbackReaderIdentity,client:String,app:String,
    repository:String,installation:String,branch:String,ownerConfirmed:Boolean):FeedbackAuthorizationConfig? {
    if(!ownerConfirmed || !validClientId(client.trim())) return null
    val config=FeedbackAuthorizationConfig(client.trim(),app.trim().toLongOrNull() ?: return null,
        repository.trim().toLongOrNull() ?: return null,installation.trim().toLongOrNull() ?: return null,branch.trim())
    return runCatching { config.binding(reader); config }.getOrNull()
}

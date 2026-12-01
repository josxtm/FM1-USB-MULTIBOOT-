package com.josxtm.visorpr.core.github

import org.json.JSONObject
import com.josxtm.visorpr.core.FeedbackContext
import com.josxtm.visorpr.core.FeedbackScreen

data class GitHubAccount(val id: Long,val login: String) {
    init { require(id>0 && login.matches(Regex("[A-Za-z0-9_][A-Za-z0-9_\\-\\[\\]]{0,99}"))) }
}
suspend fun readGitHubAccount(transport: InstallationReadTransport):GitHubAccount {
    val json=JSONObject(transport.get("/user").body)
    return GitHubAccount(json.getLong("id"),json.getString("login"))
}
// Numeric IDs, not mutable usernames/repository names. Distinct from offline sample IDs.
data class RepositoryWorkspace(val accountId:Long,val repositoryId:Long) {
    init { require(accountId>0 && repositoryId>0) }
    val accountKey get()="github-user:$accountId"
    val repositoryKey get()="github-repo:$repositoryId"
    fun feedback(screen:FeedbackScreen,selectedObject:String?=null)=
        FeedbackContext(accountKey,repositoryKey,screen,selectedObject)
    fun owns(context:FeedbackContext)=context.accountId==accountKey && context.repositoryId==repositoryKey
}

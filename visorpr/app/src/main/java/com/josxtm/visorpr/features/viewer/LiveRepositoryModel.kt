package com.josxtm.visorpr.features.viewer

import com.josxtm.visorpr.core.github.*
import com.josxtm.visorpr.features.repositories.RepositoryAccessState

// No implicit fallback to historical or previously authorized content.
fun authorizedSnapshot(state: RepositoryAccessState): PullSnapshot? {
    val snapshot = state.pullSnapshot ?: return null
    if (!state.connected || state.account == null || state.loading || state.pullLoading || state.selectedId != snapshot.repository.id) return null
    return snapshot.takeIf { state.repositories.any { repo -> repo == snapshot.repository } }
}
fun liveGraphPr(snapshot: PullSnapshot,pull: ObservedPull): SamplePr {
    require(pull in snapshot.pulls)
    val source = pull.headRepository?.let { "$it:${pull.head}" }
        ?: "${pull.head} (repositorio de origen desconocido)"
    return SamplePr(pull.number,pull.title,"",source,"${snapshot.repository.fullName}:${pull.base}",
        pull.headSha,pull.updatedAt.toString(),pull.lifecycle,snapshot.repository.fullName,snapshot.observedAt.toString(),true)
}
fun matchingChecks(pull: ObservedPull,checks: PullChecks?): PullChecks? =
    checks?.takeIf { it.number == pull.number && it.headSha == pull.headSha }

fun checksForPull(state:RepositoryAccessState,pull:ObservedPull):PullChecks? =
    listOfNotNull(matchingChecks(pull,state.checksByPull[pull.number]),matchingChecks(pull,state.checks))
        .maxByOrNull { it.observedAt }

fun observedChecksLabel(checks: PullChecks?): String {
    if(checks == null) return "Checks sin consultar"
    if(checks.runs.isEmpty()) return "Sin checks observados · CI desconocido"
    val suffix = if(checks.moreAvailable) " (parcial)" else ""
    if(checks.runs.any { it.status == "completed" && it.conclusion in setOf("failure","timed_out","action_required","startup_failure") })
        return "Checks con fallo$suffix"
    if(checks.runs.any { it.status != "completed" }) return "Checks no finalizados$suffix"
    if(checks.runs.all { it.conclusion == "success" }) return "Checks observados correctos$suffix"
    return "Checks sin éxito concluyente$suffix"
}

fun authorizedWorkspace(state: RepositoryAccessState): RepositoryWorkspace? {
    val snapshot=authorizedSnapshot(state) ?: return null
    val account=state.account ?: return null
    return RepositoryWorkspace(account.id,snapshot.repository.id)
}

package com.josxtm.visorpr.core.github

import java.util.Locale

data class AuthorizedRepository(
    val id: Long, val fullName: String, val private: Boolean, val archived: Boolean = false
) {
    init { require(id > 0 && fullName.matches(Regex("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"))) }
}
data class Page<T>(val items: List<T>, val hasNext: Boolean)
interface InstallationDirectory {
    suspend fun installations(page: Int): Page<Long>
    suspend fun repositories(installation: Long, page: Int): Page<AuthorizedRepository>
}

// A complete, account-scoped result. Errors never turn a partial result into a complete list.
class RepositoryDirectory(private val source: InstallationDirectory, private val maxPages: Int = 100) {
    init { require(maxPages > 0) }
    private suspend fun <T> readPages(fetch: suspend (Int) -> Page<T>): List<T> {
        val result = mutableListOf<T>()
        for (page in 1..maxPages) {
            val current = fetch(page)
            result += current.items
            if (!current.hasNext) return result.toList()
            require(current.items.isNotEmpty()) { "Empty continuation page" }
        }
        error("Pagination limit reached; directory incomplete")
    }
    suspend fun list(): List<AuthorizedRepository> {
        val ids = readPages(source::installations).distinct()
        require(ids.all { it > 0 })
        val result = linkedMapOf<Long,AuthorizedRepository>()
        for (id in ids) {
            for (item in readPages { page -> source.repositories(id,page) }) {
                val previous = result[item.id]
                require(previous == null || previous == item) { "Repository metadata changed during refresh" }
                result[item.id] = item
            }
        }
        return result.values.sortedBy { it.fullName.lowercase(Locale.ROOT) }
    }
}

fun filterRepositories(items: List<AuthorizedRepository>, query: String, favorites: Set<Long> = emptySet()): List<AuthorizedRepository> {
    val term = query.trim()
    return items.filter { it.fullName.contains(term,ignoreCase = true) }
        .sortedWith(compareByDescending<AuthorizedRepository> { it.id in favorites }.thenBy { it.fullName.lowercase(Locale.ROOT) })
}

// Late responses from a previous account/repo must not replace the current view.
data class RequestScope(val accountId: Long, val repositoryId: Long, val generation: Long) {
    init { require(accountId > 0 && repositoryId > 0 && generation >= 0) }
    fun accepts(response: RequestScope) = this == response
}

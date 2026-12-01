package com.josxtm.visorpr.core.github

import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test

class RepositoryDirectoryTest {
    private val a = AuthorizedRepository(1,"owner/Alpha",true)
    private val b = AuthorizedRepository(2,"org/Beta",false)
    @Test fun installationPaginationDeduplicatesById() = runBlocking {
        val source = object : InstallationDirectory {
            override suspend fun installations(page: Int) = if (page == 1) Page(listOf(10L),true) else Page(listOf(20L),false)
            override suspend fun repositories(installation: Long,page: Int) =
                if (installation == 10L && page == 1) Page(listOf(a),true)
                else if (installation == 10L) Page(listOf(b),false) else Page(listOf(a),false)
        }
        assertEquals(listOf(b,a),RepositoryDirectory(source).list())
    }
    @Test fun filtersAndFavorites() {
        assertEquals(listOf(a,b),filterRepositories(listOf(b,a),"",setOf(1L)))
        assertEquals(listOf(b),filterRepositories(listOf(a,b),"BETA"))
    }
    @Test fun lateScopeRejected() {
        assertFalse(RequestScope(1,2,2).accepts(RequestScope(1,2,1)))
        assertFalse(RequestScope(1,2,2).accepts(RequestScope(3,2,2)))
        assertTrue(RequestScope(1,2,2).accepts(RequestScope(1,2,2)))
    }
    @Test fun incompletePaginationFailsClosed() = runBlocking {
        val source = object : InstallationDirectory {
            override suspend fun installations(page: Int) = Page(listOf(1L),true)
            override suspend fun repositories(installation: Long,page: Int) = Page(listOf(a),false)
        }
        assertTrue(runCatching { RepositoryDirectory(source,2).list() }.isFailure)
    }
}

package com.josxtm.visorpr.core.data

import android.content.Context
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.Transaction
import com.josxtm.visorpr.core.FeedbackContext
import com.josxtm.visorpr.core.FeedbackDraft
import com.josxtm.visorpr.core.FeedbackScreen
import com.josxtm.visorpr.core.NormalizedPosition
import java.time.Instant
import java.util.UUID

@Entity(tableName = "node_positions", primaryKeys = ["accountId", "repositoryId", "view", "orientation", "nodeId"])
data class NodePositionRow(
    val accountId: String, val repositoryId: String, val view: String,
    val orientation: String, val nodeId: String, val x: Float, val y: Float
) {
    init {
        require(listOf(accountId, repositoryId, view, orientation, nodeId).all { it.isNotBlank() })
        NormalizedPosition(x, y)
    }
}

@Entity(tableName = "feedback_drafts", primaryKeys = ["id"])
data class FeedbackDraftRow(
    val id: String, val accountId: String, val repositoryId: String, val screen: String,
    val selectedObject: String?, val createdAt: String, val updatedAt: String,
    val appVersion: String, val text: String, val revision: Long
) {
    fun toDomain() = FeedbackDraft(UUID.fromString(id),
        FeedbackContext(accountId, repositoryId, FeedbackScreen.valueOf(screen), selectedObject),
        Instant.parse(createdAt), Instant.parse(updatedAt), appVersion, text, revision)
    companion object {
        fun from(draft: FeedbackDraft) = FeedbackDraftRow(
            draft.id.toString(), draft.context.accountId, draft.context.repositoryId,
            draft.context.screen.name, draft.context.selectedObject, draft.createdAt.toString(),
            draft.updatedAt.toString(), draft.appVersion, draft.text, draft.revision
        )
    }
}

@Dao
interface PositionDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun put(row: NodePositionRow)
    @Query("SELECT * FROM node_positions WHERE accountId = :account AND repositoryId = :repo AND view = :view AND orientation = :orientation")
    suspend fun read(account: String, repo: String, view: String, orientation: String): List<NodePositionRow>
    @Query("DELETE FROM node_positions WHERE accountId = :account AND repositoryId = :repo AND view = :view AND orientation = :orientation")
    suspend fun reset(account: String, repo: String, view: String, orientation: String)
}

@Dao
abstract class FeedbackDao {
    @Insert(onConflict = OnConflictStrategy.IGNORE)
    abstract suspend fun insert(row: FeedbackDraftRow): Long
    @Query("SELECT * FROM feedback_drafts WHERE id = :id")
    abstract suspend fun read(id: String): FeedbackDraftRow?
    @Query("SELECT * FROM feedback_drafts WHERE accountId = :account AND repositoryId = :repo ORDER BY updatedAt DESC")
    abstract suspend fun list(account: String, repo: String): List<FeedbackDraftRow>
    @Query("UPDATE feedback_drafts SET text = :text, updatedAt = :updated, revision = :revision WHERE id = :id AND revision < :revision")
    abstract suspend fun updateText(id: String, text: String, updated: String, revision: Long): Int
    @Transaction
    open suspend fun save(draft: FeedbackDraftRow): Boolean {
        val domain = draft.toDomain()
        val current = read(draft.id)
        if (current == null) return insert(draft) != -1L
        val old = current.toDomain()
        require(old.context == domain.context && old.createdAt == domain.createdAt && old.appVersion == domain.appVersion) {
            "Feedback identity/context cannot be changed"
        }
        if (old.revision == domain.revision) return current == draft
        if (old.revision > domain.revision || domain.updatedAt.isBefore(old.updatedAt)) return false
        return updateText(draft.id, draft.text, draft.updatedAt, draft.revision) == 1
    }
}

@Database(entities = [NodePositionRow::class, FeedbackDraftRow::class], version = 1, exportSchema = true)
abstract class LocalDatabase : RoomDatabase() {
    abstract fun positions(): PositionDao
    abstract fun feedback(): FeedbackDao
    companion object {
        @Volatile private var instance: LocalDatabase? = null
        fun get(context: Context): LocalDatabase = instance ?: synchronized(this) {
            instance ?: Room.databaseBuilder(context.applicationContext, LocalDatabase::class.java, "visorpr.db")
                .build().also { instance = it }
        }
    }
}

package com.josxtm.fm1compatibility

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import android.content.ContentValues
import org.json.JSONArray

/** Durable outbox. Use on an IO worker, never on the LCD receiver. */
class CompatibilityOutbox(context: Context) :
    SQLiteOpenHelper(context.applicationContext, "fm1_compatibility_outbox.db", null, 1) {
    data class Entry(val id: String, val source: String, val row: List<String>)

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("CREATE TABLE outbox (id TEXT PRIMARY KEY, source TEXT NOT NULL, payload TEXT NOT NULL, created INTEGER NOT NULL, sent INTEGER NOT NULL DEFAULT 0)")
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        error("Explicit migration required")
    }

    fun enqueue(source: String, row: List<String>) {
        CompatibilityData.validateRow(source, row)
        val payload = JSONArray(row).toString()
        val db = writableDatabase
        db.beginTransaction()
        try {
            val existing = db.rawQuery("SELECT source,payload FROM outbox WHERE id=?", arrayOf(row[0])).use {
                if (it.moveToFirst()) Pair(it.getString(0), it.getString(1)) else null
            }
            if (existing == null) {
                db.insertOrThrow("outbox", null, ContentValues().apply {
                    put("id", row[0]); put("source", source); put("payload", payload)
                    put("created", System.currentTimeMillis())
                })
            } else require(existing == Pair(source, payload)) { "Conflicting validation ID" }
            db.setTransactionSuccessful()
        } finally { db.endTransaction() }
    }

    fun pending(limit: Int = 50): List<Entry> {
        require(limit in 1..500)
        return entries("sent=0", limit)
    }

    fun history(limit: Int = 100): List<Entry> {
        require(limit in 1..500)
        return entries("sent=1", limit)
    }

    private fun entries(filter: String, limit: Int): List<Entry> =
        readableDatabase.rawQuery(
            "SELECT id,source,payload FROM outbox WHERE $filter ORDER BY CASE WHEN sent=0 THEN created END ASC, created DESC,id LIMIT ?",
            arrayOf(limit.toString())
        ).use { c ->
            val entries = mutableListOf<Entry>()
            while (c.moveToNext()) {
                val a = JSONArray(c.getString(2))
                entries.add(Entry(c.getString(0), c.getString(1), List(a.length()) { a.getString(it) }))
            }
            entries
        }

    fun importPending(entries: List<Entry>, source: String) {
        require(entries.all { it.source == source })
        val db = writableDatabase
        db.beginTransaction()
        try {
            entries.forEach { enqueue(it.source, it.row) }
            db.setTransactionSuccessful()
        } finally {
            db.endTransaction()
        }
    }

    fun acknowledge(id: String) {
        writableDatabase.update("outbox", ContentValues().apply { put("sent", 1) }, "id=?", arrayOf(id))
    }

    fun pendingCount(): Long = readableDatabase.rawQuery("SELECT COUNT(*) FROM outbox WHERE sent=0", null).use {
        it.moveToFirst(); it.getLong(0)
    }
}

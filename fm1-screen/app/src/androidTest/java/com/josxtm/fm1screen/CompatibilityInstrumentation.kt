package com.josxtm.fm1screen

import android.app.Activity
import android.app.Instrumentation
import android.os.Bundle
import com.josxtm.fm1compatibility.CompatibilityCredentials
import com.josxtm.fm1compatibility.CompatibilityOutbox
import com.josxtm.fm1compatibility.flushCompatibilityOutbox
import java.io.IOException
import java.time.Instant
import java.util.UUID

class CompatibilityInstrumentation : Instrumentation() {
    private var feluccaOffline = false

    override fun onCreate(arguments: Bundle) {
        super.onCreate(arguments)
        feluccaOffline = arguments.getString("feluccaOffline") == "true"
        start()
    }

    override fun onStart() {
        super.onStart()
        val result = Bundle()
        try {
            if (feluccaOffline) {
                com.josxtm.fm1screen.felucca.FeluccaDeviceProbe.verify(this)
                com.josxtm.fm1screen.felucca.FeluccaPanelProbe.verify(this)
                com.josxtm.fm1screen.felucca.FeluccaMainOverlayProbe.verify(this)
                result.putString("result", "FM1_FELUCCA_OFFLINE_PASS")
                finish(Activity.RESULT_OK, result)
                return
            }
            val row = listOf(UUID.randomUUID().toString(), Instant.now().toString(), "fixture", "01.02", "29",
                "pass", "BIG SCREEN", "USB", "23.5", "pending", "partial", "fail", "Prueba local Ñ")
            CompatibilityOutbox(targetContext).use { box ->
                box.enqueue("SCREEN", row)
                box.enqueue("SCREEN", row)
                check(box.pendingCount() == 1L)
                val failure = runCatching { flushCompatibilityOutbox(box, "SCREEN") { _, _ ->
                    throw IOException("red simulada")
                } }.exceptionOrNull()
                check(failure is IOException && box.pending().single().row == row)
            }
            CompatibilityOutbox(targetContext).use { box ->
                val pending = box.pending().single()
                check(pending.id == row[0] && pending.row == row)
                box.importPending(listOf(pending, pending), "SCREEN")
                check(box.pendingCount() == 1L)
                val changed = row.toMutableList().apply { set(12, "Conflicto") }
                val extra = row.toMutableList().apply { set(0, UUID.randomUUID().toString()) }
                check(runCatching { box.importPending(listOf(
                    CompatibilityOutbox.Entry(extra[0], "SCREEN", extra),
                    CompatibilityOutbox.Entry(row[0], "SCREEN", changed),
                ), "SCREEN") }.isFailure)
                check(box.pendingCount() == 1L)
                flushCompatibilityOutbox(box, "SCREEN") { source, content ->
                    check(source == "SCREEN" && content == row)
                    true
                }
                check(box.pendingCount() == 0L && box.history().single().row == row)
                box.importPending(listOf(pending), "SCREEN")
                check(box.pendingCount() == 0L)
            }
            val secret = UUID.randomUUID().toString()
            val credentials = CompatibilityCredentials(targetContext)
            credentials.write(secret)
            check(CompatibilityCredentials(targetContext).read() == secret)
            val prefs = targetContext.getSharedPreferences("fm1_compatibility_credentials", 0)
            check(secret !in prefs.all.toString() && prefs.contains("encrypted"))
            credentials.write(null)
            check(credentials.read() == null)
            result.putString("result", "FM1_COMPATIBILITY_PASS")
            finish(Activity.RESULT_OK, result)
        } catch (error: Throwable) {
            result.putString("error", error.stackTraceToString())
            finish(Activity.RESULT_CANCELED, result)
        }
    }
}

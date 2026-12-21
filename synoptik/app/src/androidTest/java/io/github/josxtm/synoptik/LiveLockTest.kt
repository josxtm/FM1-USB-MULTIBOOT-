package io.github.josxtm.synoptik

import android.content.Intent
import android.os.SystemClock
import android.view.KeyEvent
import android.view.accessibility.AccessibilityNodeInfo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class LiveLockTest {
    @Test fun replayStaysReplayAndBothExitsRequireConfirmation() {
        val instrument = InstrumentationRegistry.getInstrumentation()
        val ui = instrument.uiAutomation
        val activity = instrument.startActivitySync(Intent(instrument.targetContext, MainActivity::class.java)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        fun node(text: String): AccessibilityNodeInfo {
            repeat(60) {
                val match = ui.rootInActiveWindow?.findAccessibilityNodeInfosByText(text)
                    ?.firstOrNull { it.isVisibleToUser }
                if (match != null) return match
                SystemClock.sleep(100)
            }
            error("Missing control: $text")
        }
        fun click(text: String) {
            var target = node(text)
            while (!target.isClickable) target = checkNotNull(target.parent)
            assertTrue(target.performAction(AccessibilityNodeInfo.ACTION_CLICK))
            instrument.waitForIdleSync()
        }
        try {
            click("Bloquear Studio")
            assertEquals("REPLAY", node("REPLAY").text.toString())
            assertTrue(requireNotNull(ui.rootInActiveWindow).findAccessibilityNodeInfosByText("Abrir vídeo").isEmpty())
            click("Salir")
            click("Cancelar")
            node("REPLAY")
            instrument.sendKeyDownUpSync(KeyEvent.KEYCODE_BACK)
            click("Salir del bloqueo")
            node("Bloquear Studio")
        } finally {
            instrument.runOnMainSync { activity.finish() }
        }
    }
}

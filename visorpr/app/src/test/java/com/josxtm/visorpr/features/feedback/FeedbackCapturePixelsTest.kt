package com.josxtm.visorpr.features.feedback

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.getUnclippedBoundsInRoot
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import com.josxtm.visorpr.MainActivity
import com.josxtm.visorpr.core.FeedbackContext
import com.josxtm.visorpr.core.FeedbackDraft
import com.josxtm.visorpr.core.FeedbackScreen
import java.io.ByteArrayOutputStream
import java.util.concurrent.atomic.AtomicReference
import kotlin.math.roundToInt
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import org.robolectric.shadows.ShadowLog

/** Tests the production capture callback with a synthetic solid background.
 * Does not extract private app files or claim physical-device validation.
 */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "w1100dp-h700dp-land-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class FeedbackCapturePixelsTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()

    @Test fun capturedPngContainsCurrentViewerPixelsUnderTheFloatingPanel() {
        val activity = ui.activity
        val context = FeedbackContext("qa", "capture-fixture", FeedbackScreen.RELATIONS)
        val draft = FeedbackDraft.create(context, "qa")
        val color = mutableStateOf(Color(0xFF31A247))
        val captured = AtomicReference<Bitmap?>()
        ui.runOnUiThread {
            activity.getSharedPreferences("feedback_panel_lab", 0).edit()
                .putFloat("x-RELATIONS", 0f).putFloat("y-RELATIONS", 0f).commit()
            val speech = LocalSpeech(activity)
            activity.setContent {
                MaterialTheme {
                    FeedbackOverlay(
                        state = FeedbackEditorState(draft, DraftSaveState.SAVED_LOCAL),
                        onEdit = {}, onRetry = {}, onFlush = {}, speech = speech,
                        attachments = emptyList(), attachmentBusy = false, attachmentMessage = "",
                        onAttach = {}, onRemoveAttachment = {}, onCapture = { captured.set(it) },
                        onPreview = { _, _ -> null }, history = emptyList(), historyMessage = "",
                        onHistory = {}, onOpenDraft = {}, onNewDraft = {},
                        currentContext = context, activate = {}, allowDictation = false
                    ) { open ->
                        Box(Modifier.fillMaxSize().background(color.value).testTag("qa_capture_background")) {
                            TextButton(onClick = open, modifier = Modifier.align(Alignment.BottomEnd)) {
                                Text("Abrir panel QA")
                            }
                        }
                    }
                }
            }
        }
        ui.onNodeWithText("Abrir panel QA").performClick()
        ui.onNodeWithText("Guardado local").assertIsDisplayed()
        val background = ui.onNodeWithTag("qa_capture_background", useUnmergedTree = true)
            .getUnclippedBoundsInRoot()
        val panel = ui.onNodeWithTag("visorpr_feedback_panel", useUnmergedTree = true)
            .getUnclippedBoundsInRoot()
        // The probe is strictly inside the overlay, away from rounded corners.
        val rootX = (panel.left.value + panel.right.value) / 2f
        val rootY = (panel.top.value + panel.bottom.value) / 2f
        assertTrue(rootX > background.left.value && rootX < background.right.value)
        assertTrue(rootY > background.top.value && rootY < background.bottom.value)
        val x = (rootX - background.left.value).roundToInt()
        val y = (rootY - background.top.value).roundToInt()

        fun captureAndCheck(expected: Int) {
            captured.set(null)
            val previous = ShadowLog.getLogsForTag("VisorPRCapture").size
            fun stages() = ShadowLog.getLogsForTag("VisorPRCapture").drop(previous).map { it.msg }
            ui.onNodeWithText("📷 Captura").assertIsEnabled().performClick()
            try {
                ui.waitUntil(10_000) {
                    captured.get() != null || stages().any {
                        it.startsWith("failed:") || it == "discarded-origin" ||
                            it == "request-rejected" || it == "cancelled" || it == "finished"
                    }
                }
            } catch (failure: AssertionError) {
                throw AssertionError("Capture did not complete; stages: ${stages()}", failure)
            } catch (failure: Exception) {
                throw AssertionError("Capture did not complete; stages: ${stages()}", failure)
            }
            val bitmap = captured.get() ?: throw AssertionError("No bitmap delivered; stages: ${stages()}")
            val png = ByteArrayOutputStream().use { out ->
                assertTrue(bitmap.compress(Bitmap.CompressFormat.PNG, 100, out))
                out.toByteArray()
            }
            val decoded = checkNotNull(BitmapFactory.decodeByteArray(png, 0, png.size))
            try {
                assertEquals((background.right.value - background.left.value).roundToInt(), decoded.width)
                assertEquals((background.bottom.value - background.top.value).roundToInt(), decoded.height)
                for (dy in -4..4) for (dx in -4..4) {
                    assertEquals("Unexpected pixel underneath Feedback", expected, decoded.getPixel(x + dx, y + dy))
                }
            } finally { decoded.recycle() }
        }
        captureAndCheck(0xFF31A247.toInt())
        // Change the actual viewer while Feedback remains open. A stale capture fails.
        ui.runOnIdle { color.value = Color(0xFFD04C2F) }
        ui.waitForIdle()
        captureAndCheck(0xFFD04C2F.toInt())
    }
}

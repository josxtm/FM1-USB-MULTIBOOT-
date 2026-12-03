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
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performScrollTo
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
import androidx.test.ext.junit.runners.AndroidJUnit4

/** Tests the production capture callback with a synthetic solid background.
 * Does not extract private app files or claim physical-device validation.
 */
@RunWith(AndroidJUnit4::class)
class FeedbackCapturePixelsTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()

    @Test fun capturedPngContainsOnlyCurrentViewerAboveDock() {
        val activity = ui.activity
        val context = FeedbackContext("qa", "capture-fixture", FeedbackScreen.RELATIONS)
        val draft = FeedbackDraft.create(context, "qa")
        val color = mutableStateOf(Color(0xFF31A247))
        val captured = AtomicReference<Bitmap?>()
        ui.runOnUiThread {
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
        val viewer = ui.onNodeWithTag("qa_capture_background", useUnmergedTree = true)
        val dock = ui.onNodeWithTag("visorpr_feedback_panel", useUnmergedTree = true)
        val background = viewer.getUnclippedBoundsInRoot()
        val panel = dock.getUnclippedBoundsInRoot()
        assertTrue(background.bottom > background.top && panel.bottom > panel.top)
        assertTrue(background.bottom <= panel.top)
        ui.onNodeWithText("−").performClick()
        val folded = viewer.getUnclippedBoundsInRoot()
        assertTrue(folded.bottom - folded.top > background.bottom - background.top)
        ui.onNodeWithText("Abrir").performClick()
        assertEquals(background, viewer.getUnclippedBoundsInRoot())
        val density = activity.resources.displayMetrics.density

        fun captureAndCheck(expected: Int) {
            captured.set(null)
            ui.onNodeWithText("📷 Captura").performScrollTo().assertIsEnabled().performClick()
            ui.waitUntil(10_000) {
                captured.get() != null ||
                    ui.onAllNodesWithText("No se pudo capturar el fondo de la app.")
                        .fetchSemanticsNodes().isNotEmpty()
            }
            val bitmap = captured.get() ?: throw AssertionError("Android graphics readback failed; inspect VisorPRCapture logcat")
            val png = ByteArrayOutputStream().use { out ->
                assertTrue(bitmap.compress(Bitmap.CompressFormat.PNG, 100, out))
                out.toByteArray()
            }
            val decoded = checkNotNull(BitmapFactory.decodeByteArray(png, 0, png.size))
            try {
                assertEquals(((background.right.value - background.left.value) * density).roundToInt(), decoded.width)
                assertEquals(((background.bottom.value - background.top.value) * density).roundToInt(), decoded.height)
                // Probe all four corners and the center, outside the viewer button's text.
                for ((x, y) in listOf(0 to 0, decoded.width - 1 to 0,
                    0 to decoded.height - 1, decoded.width - 1 to decoded.height - 1,
                    decoded.width / 2 to decoded.height / 2)) {
                    assertEquals("Unexpected viewer pixel", expected, decoded.getPixel(x, y))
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

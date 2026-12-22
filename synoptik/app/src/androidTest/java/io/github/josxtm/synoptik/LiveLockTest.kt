package io.github.josxtm.synoptik

import androidx.compose.ui.test.assertHeightIsAtLeast
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertWidthIsAtLeast
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.unit.dp
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class LiveLockTest {
    @get:Rule val studio = createAndroidComposeRule<MainActivity>()

    @Test fun replayStaysReplayAndBothExitsRequireConfirmation() {
        studio.onNodeWithText("Bloquear Studio").assertIsDisplayed().performClick()
        studio.onNodeWithText("REPLAY").assertIsDisplayed()
        studio.onNodeWithText("Abrir vídeo").assertDoesNotExist()
        studio.onNodeWithText("Salir").assertIsDisplayed()
            .assertWidthIsAtLeast(48.dp).assertHeightIsAtLeast(48.dp).performClick()
        studio.onNodeWithText("Cancelar").assertIsDisplayed().performClick()
        studio.onNodeWithText("REPLAY").assertIsDisplayed()
        studio.runOnIdle { studio.activity.onBackPressedDispatcher.onBackPressed() }
        studio.onNodeWithText("Salir del bloqueo").assertIsDisplayed().performClick()
        studio.onNodeWithText("Bloquear Studio").assertIsDisplayed()
    }
}

package com.josxtm.visorpr.features.viewer

import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.hasSetTextAction
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipe
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.test.getUnclippedBoundsInRoot
import com.josxtm.visorpr.MainActivity
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "w1100dp-h700dp-land-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class ViewerJourneyTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()

    @Test fun selectedPullAndMovedNodeSurviveReopeningTheMap() {
        val pr = OfflineSample.pulls.last()
        ui.onNodeWithText(pr.title).performScrollTo().performClick()
        ui.onNodeWithText("Ver relaciones").performScrollTo().performClick()
        ui.onNodeWithText("Relaciones · PR #${pr.number}").assertIsDisplayed()

        val origin = ui.onNodeWithContentDescription("Rama de origen ${pr.head}")
        ui.waitUntil(10_000) { ui.onAllNodesWithContentDescription("Rama de origen ${pr.head}").fetchSemanticsNodes().isNotEmpty() }
        origin.performClick()
        ui.onNodeWithText("Rama de origen · ${pr.head}").assertIsDisplayed()
        val before = origin.getUnclippedBoundsInRoot()
        origin.performTouchInput { swipe(center, center + Offset(70f, 35f), 400) }
        val after = origin.getUnclippedBoundsInRoot()
        assertNotEquals(before, after)
        ui.onNodeWithText("Agenda", ignoreCase = false).performClick()
        ui.onNodeWithText("Relaciones", ignoreCase = false).performClick()
        assertEquals(after, origin.getUnclippedBoundsInRoot())
        ui.onNodeWithText("Rama de origen · ${pr.head}").assertIsDisplayed()
    }

    @Test fun existingNoteKeepsItsOriginWhenTheViewerChanges() {
        val pr = OfflineSample.pulls.first()
        ui.onNodeWithText("Feedback").performClick()
        ui.waitUntil(15_000) {
            ui.onAllNodesWithText("Guardado local").fetchSemanticsNodes().isNotEmpty()
        }
        ui.onNode(hasSetTextAction()).performTextInput("Comprobar el origen")
        ui.onNodeWithContentDescription("Cerrar Feedback").performClick()
        ui.onNodeWithText("Relaciones").performClick()
        ui.onNodeWithText("Feedback").performClick()
        ui.onNodeWithText("Comprobar el origen").assertIsDisplayed()
        ui.onNodeWithText("Agenda · PR #${pr.number}").assertIsDisplayed()
        ui.onNodeWithText("📷 Captura").assertIsNotEnabled()
    }
}

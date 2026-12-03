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
        ui.onNodeWithContentDescription("Modo PR").performClick()
        ui.onNodeWithText("Agenda", ignoreCase=false).performClick()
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

    @Test fun fullscreenHidesNavigationAndRestoresIt() {
        ui.onNodeWithContentDescription("Modo PR").performClick()
        ui.onNodeWithContentDescription("Pantalla completa").performClick()
        ui.onNodeWithText("Agenda",ignoreCase=false).assertDoesNotExist()
        ui.onNodeWithContentDescription("Modo PR").assertDoesNotExist()
        ui.onNodeWithContentDescription("Salir de pantalla completa").assertIsDisplayed()
        ui.onNodeWithContentDescription("Salir de pantalla completa").performClick()
        ui.onNodeWithText("Agenda",ignoreCase=false).assertIsDisplayed()
        ui.onNodeWithContentDescription("Modo PR").assertIsDisplayed()
    }

    @Test fun feedbackIsAbsentFromAllViewerModes() {
        ui.onNodeWithText("Feedback").assertDoesNotExist()
        ui.onNodeWithContentDescription("Modo PR").performClick()
        ui.onNodeWithText("Agenda",ignoreCase=false).performClick()
        ui.onNodeWithText("Feedback").assertDoesNotExist()
        ui.onNodeWithText("Relaciones",ignoreCase=false).performClick()
        ui.onNodeWithText("Feedback").assertDoesNotExist()
    }
}

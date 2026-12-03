package com.josxtm.visorpr.features.viewer

import android.view.WindowInsets
import android.os.Build
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.filters.SdkSuppress
import com.josxtm.visorpr.MainActivity
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
@SdkSuppress(minSdkVersion=30)
class FullscreenInsetsTest {
    @get:Rule val ui=createAndroidComposeRule<MainActivity>()

    private fun systemBarsVisible(expected:Boolean):Boolean {
        var matches=false
        ui.runOnUiThread {
            val insets=ui.activity.window.decorView.rootWindowInsets
            matches=insets!=null &&
                insets.isVisible(WindowInsets.Type.statusBars())==expected &&
                insets.isVisible(WindowInsets.Type.navigationBars())==expected
        }
        return matches
    }

    @Test fun fullscreenHidesAndRestoresActualSystemBars() {
        ui.onNodeWithContentDescription("Modo PR").performClick()
        ui.waitUntil(10_000) { systemBarsVisible(true) }
        ui.onNodeWithContentDescription("Pantalla completa").performClick()
        ui.waitUntil(10_000) { systemBarsVisible(false) }
        ui.onNodeWithText("Agenda",ignoreCase=false).assertDoesNotExist()
        ui.onNodeWithContentDescription("Salir de pantalla completa").performClick()
        ui.waitUntil(10_000) { systemBarsVisible(true) }
        ui.onNodeWithContentDescription("Modo PR").assertExists()
    }
}

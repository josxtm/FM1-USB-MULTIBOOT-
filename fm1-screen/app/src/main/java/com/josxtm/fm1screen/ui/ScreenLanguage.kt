// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.ui

import android.content.res.Configuration
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalConfiguration
import android.content.res.Resources
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import kotlin.math.abs
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.selected
import java.util.Locale

enum class ScreenLanguage(val tag: String, val label: String) {
    ES("es", "ES"), EN("en", "UK/USA"), DE("de", "DE"), FR("fr", "FR"),
    ZH("zh-CN", "中文"), JA("ja", "日本語"), RU("ru", "РУС");
    companion object {
        fun from(tag: String?) = entries.firstOrNull { it.tag == tag } ?: ES
    }
}
private val LocalScreenResources = compositionLocalOf<Resources?> { null }

@Composable
internal fun screenString(id: Int, vararg args: Any): String {
    val resources = LocalScreenResources.current ?: LocalContext.current.resources
    return if (args.isEmpty()) resources.getString(id) else resources.getString(id, *args)
}

val LocalScreenLanguage = compositionLocalOf { ScreenLanguage.ES }
val LocalLanguageChange = compositionLocalOf<((ScreenLanguage) -> Unit)?> { null }

@Composable
fun ScreenLanguageProvider(language: ScreenLanguage, change: (ScreenLanguage) -> Unit, content: @Composable () -> Unit) {
    val context = LocalContext.current
    val configuration = LocalConfiguration.current
    val localized = remember(context, configuration, language) {
        context.createConfigurationContext(Configuration(configuration).apply {
            setLocale(Locale.forLanguageTag(language.tag))
        })
    }
    CompositionLocalProvider(LocalScreenLanguage provides language, LocalLanguageChange provides change,
        LocalScreenResources provides localized.resources, content = content)
}

@Composable
fun LanguageSelector(color: Color, accent: Color, height: Float, font: Float,
                     modifier: Modifier = Modifier, onPageSwipe: ((Int) -> Unit)? = null) {
    val change = LocalLanguageChange.current ?: return
    val active = LocalScreenLanguage.current
    val scroll = rememberScrollState()
    val pageSwipe by rememberUpdatedState(onPageSwipe)
    // An overflowing strip owns horizontal scroll. When all languages fit, a
    // deliberate swipe navigates the panel; a stationary tap selects a locale.
    // Initial-pass consumption cancels a child click only after the swipe threshold.
    val navigation = if (onPageSwipe == null) Modifier else Modifier.pointerInput(scroll) {
        awaitEachGesture {
            val down = awaitFirstDown(requireUnconsumed = false, pass = PointerEventPass.Initial)
            if (scroll.maxValue != 0) return@awaitEachGesture
            var direction = 0
            while (true) {
                val event = awaitPointerEvent(PointerEventPass.Initial)
                val point = event.changes.firstOrNull { it.id == down.id } ?: break
                val dx = (point.position.x - down.position.x) / density
                val dy = (point.position.y - down.position.y) / density
                if (direction == 0 && abs(dx) > 60 && abs(dx) > abs(dy) * 1.3f) {
                    direction = if (dx < 0) 1 else -1
                }
                if (direction != 0) point.consume()
                if (!point.pressed) {
                    if (direction != 0) pageSwipe?.invoke(direction)
                    break
                }
            }
        }
    }
    Row(modifier.testTag("language-selector").clipToBounds().then(navigation)
        .horizontalScroll(scroll, enabled = onPageSwipe == null || scroll.maxValue > 0),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(3.dp)) {
        ScreenLanguage.entries.forEach { language ->
            Box(Modifier.height(height.dp).background(if (active == language) accent.copy(alpha = .28f) else color.copy(alpha = .07f), RoundedCornerShape(6.dp))
                .clickable { change(language) }.semantics { selected = active == language }
                .testTag("language-" + language.tag).padding(horizontal = 5.dp), contentAlignment = Alignment.Center) {
                BasicText(language.label, style = TextStyle(color = color, fontSize = font.coerceIn(7f, 13f).sp), maxLines = 1)
            }
        }
    }
}

package io.github.josxtm.synoptik

internal data class PanelBounds(val x: Float, val y: Float, val width: Float, val height: Float) {
    fun drag(dx: Float, dy: Float, resize: Boolean) = if (resize) {
        copy(width = (width + dx).coerceIn(.18f, (1 - x).coerceAtLeast(.18f)),
            height = (height + dy).coerceIn(.18f, (1 - y).coerceAtLeast(.18f)))
    } else {
        copy(x = (x + dx).coerceIn(0f, 1 - width), y = (y + dy).coerceIn(0f, 1 - height))
    }
}

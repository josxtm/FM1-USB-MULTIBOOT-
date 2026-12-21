package io.github.josxtm.synoptik

import org.junit.Assert.*
import org.junit.Test

class PanelBoundsTest {
    @Test fun gesturesStayInsideAndDoNotMoveOtherPanels() {
        val a = PanelBounds(0f, 0f, .5f, .75f)
        val b = a.drag(3f, 3f, false)
        assertEquals(PanelBounds(.5f, .25f, .5f, .75f), b)
        assertEquals(b, b.drag(2f, 2f, true))
        assertEquals(.18f, b.drag(-1f, 0f, true).width, .001f)
        assertEquals(0f, a.x, 0f)
    }
}

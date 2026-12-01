package com.josxtm.visorpr.core

import org.junit.Assert.*
import org.junit.Test

class NodeLayoutTest {
    @Test fun rotationRestoresRelativePosition() {
        val p = normalizePosition(Point(200f, 100f), 500f, 250f, 100f, 50f)
        assertEquals(NormalizedPosition(.5f,.5f), p)
        assertEquals(Point(75f,225f), restorePosition(p,250f,500f,100f,50f))
    }
    @Test fun oversizedViewportSafe() {
        assertEquals(NormalizedPosition(0f,0f), normalizePosition(Point(15f,20f),30f,30f,100f,100f))
    }
    @Test fun anchorRight() { assertEquals(Point(100f,25f), edgeAnchor(NodeRect(0f,0f,100f,50f), Point(200f,25f))) }
    @Test fun anchorTop() { assertEquals(Point(50f,0f), edgeAnchor(NodeRect(0f,0f,100f,50f), Point(50f,-10f))) }
    @Test fun anchorDiagonal() { assertEquals(Point(75f,50f), edgeAnchor(NodeRect(0f,0f,100f,50f), Point(100f,75f))) }
}

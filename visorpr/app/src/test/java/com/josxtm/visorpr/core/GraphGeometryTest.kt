package com.josxtm.visorpr.core

import org.junit.Assert.assertEquals
import org.junit.Test

class GraphGeometryTest {
    @Test fun clampNegativeCoordinates() {
        assertEquals(Point(0f, 0f), clampPosition(Point(-10f, -20f), 500f, 300f, 100f, 50f))
    }
    @Test fun clampBottomRight() {
        assertEquals(Point(400f, 250f), clampPosition(Point(490f, 290f), 500f, 300f, 100f, 50f))
    }
    @Test fun preserveValidPosition() {
        assertEquals(Point(20f, 30f), clampPosition(Point(20f, 30f), 500f, 300f, 100f, 50f))
    }
    @Test fun oversizedPanelAnchorsToOrigin() {
        assertEquals(Point(0f, 0f), clampPosition(Point(20f, 30f), 50f, 40f, 100f, 50f))
    }
}

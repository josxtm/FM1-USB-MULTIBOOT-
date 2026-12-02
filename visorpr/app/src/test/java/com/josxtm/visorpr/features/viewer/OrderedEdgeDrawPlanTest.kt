package com.josxtm.visorpr.features.viewer

import org.junit.Assert.assertEquals
import org.junit.Test

class OrderedEdgeDrawPlanTest {
    @Test fun preservesDrawOrderAndStaticGeometryAcrossDragAndRestore() {
        assertEquals(600, verifyOrderedEdgePlan())
    }
}

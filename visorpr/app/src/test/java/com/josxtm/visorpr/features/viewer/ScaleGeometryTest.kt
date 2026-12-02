package com.josxtm.visorpr.features.viewer

import org.junit.Test

class ScaleGeometryTest {
    @Test fun onlyIncidentSegmentsAreRecomputedDuringRepeatedDrags() {
        ScaleGraphFixture.sizes.forEach { verifyScaleGeometry(it) }
    }
}

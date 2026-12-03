package com.josxtm.visorpr.core

import org.junit.Assert.*
import org.junit.Test

class DragPositionTest {
    private fun move(current: Point, delta: Point) =
        dragPosition(current, delta, 500f, 300f, 100f, 50f)

    @Test fun nonFiniteDeltasRejected() {
        for (invalid in listOf(Float.NaN, Float.POSITIVE_INFINITY, Float.NEGATIVE_INFINITY)) {
            assertNull(move(Point(20f,30f),Point(invalid,1f)))
            assertNull(move(Point(20f,30f),Point(1f,invalid)))
        }
    }

    @Test fun overflowingAdditionRejected() {
        assertNull(dragPosition(Point(Float.MAX_VALUE,0f),Point(Float.MAX_VALUE,0f),
            Float.MAX_VALUE,300f,100f,50f))
    }

    @Test fun zeroAndOutwardAtBoundaryAreNoOps() {
        assertNull(move(Point(20f,30f),Point(0f,-0f)))
        assertNull(move(Point(0f,0f),Point(-20f,-30f)))
        assertNull(move(Point(400f,250f),Point(20f,30f)))
    }

    @Test fun clampsButRetainsMovementOnOtherAxis() {
        assertEquals(NormalizedPosition(1f,.2f),
            move(Point(390f,40f),Point(30f,10f)))
        assertEquals(NormalizedPosition(0f,.2f),
            move(Point(10f,40f),Point(-30f,10f)))
    }

    @Test fun subpixelMotionIsNotRoundedAway() {
        val p = checkNotNull(move(Point(20f,30f),Point(.125f,.25f)))
        val restored = restorePosition(p,500f,300f,100f,50f)
        assertEquals(20.125f,restored.x,.0001f)
        assertEquals(30.25f,restored.y,.0001f)
    }

    @Test fun consecutiveMotionAndInvalidInputPreserveLastValidPosition() {
        var p = Point(20f,30f)
        repeat(1000) {
            move(p,Point(Float.NaN,1f))?.let {
                fail("Non-finite movement accepted")
            }
            p = restorePosition(checkNotNull(move(p,Point(.125f,.125f))),500f,300f,100f,50f)
        }
        assertEquals(145f,p.x,.01f)
        assertEquals(155f,p.y,.01f)
    }
}

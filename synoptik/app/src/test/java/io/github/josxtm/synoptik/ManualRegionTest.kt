package io.github.josxtm.synoptik

import org.junit.Assert.*
import org.junit.Test

class ManualRegionTest {
    private val reference = defaultRegions(true).first()

    @Test fun demoRegionsHaveDifferentDimensionsAndIndependentIds() {
        val (a, b) = defaultRegions(true)
        assertTrue(a.isValid(640, 360))
        assertTrue(b.isValid(640, 360))
        assertNotEquals(a.id, b.id)
        assertEquals(480, a.aspect.height)
        assertEquals(270, b.aspect.height)
    }

    @Test fun invalidShapesAreRejected() {
        val q = reference.corners
        listOf(
            q.reversed(),
            listOf(q[0], q[2], q[1], q[3]),
            listOf(q[0], q[0], q[2], q[3]),
            q.map { Point(it.x * .0001f, it.y * .0001f) },
            q.dropLast(1),
        ).forEach { assertFalse(reference.copy(corners = it).isValid(640, 360)) }
        assertFalse(reference.withCorner(0, Point(Float.NaN, .3f)).isValid(640, 360))
        assertFalse(reference.withCorner(0, Point(-.1f, .3f)).isValid(640, 360))
        assertFalse(reference.isValid(1, 360))
        assertFalse(reference.isValid(640, 1))
    }

    @Test fun editingOneCornerPreservesTheOriginal() {
        val original = reference.corners.first()
        val point = Point(.15f, .25f)
        val edited = reference.withCorner(0, point)
        assertEquals(original, reference.corners.first())
        assertEquals(point, edited.corners.first())
        assertEquals(reference.corners.drop(1), edited.corners.drop(1))
    }
}

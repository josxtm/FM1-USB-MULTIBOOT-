package io.github.josxtm.synoptik

import org.junit.Assert.*
import org.junit.Test

class OrientationTest {
    @Test fun allQuarterTurnsAndReflectionsArePermutations() {
        val base = defaultRegions(false).first()
        for (t in 0..3) for (x in listOf(false,true)) for (y in listOf(false,true)) {
            val region = base.copy(turns=t, mirrorX=x, mirrorY=y)
            assertEquals(listOf(0,1,2,3), region.outputCornerIndices().sorted())
            assertEquals(base.corners, region.corners)
            assertTrue(region.isValid(1920,1080))
        }
    }
    @Test fun directionAndWrap() {
        val base = defaultRegions(false).first()
        assertEquals(listOf(1,2,3,0), base.rotated(1).outputCornerIndices())
        assertEquals(listOf(2,3,0,1), base.rotated(2).outputCornerIndices())
        assertEquals(listOf(3,0,1,2), base.rotated(-1).outputCornerIndices())
        assertEquals(base, base.rotated(4))
        assertEquals(listOf(1,0,3,2), base.copy(mirrorX=true).outputCornerIndices())
        assertEquals(listOf(3,2,1,0), base.copy(mirrorY=true).outputCornerIndices())
    }
    @Test fun panelsRemainIndependent() {
        val panels = defaultRegions(false)
        val edited = panels.toMutableList().apply { set(0, get(0).rotated(2)) }
        assertEquals(2, edited[0].turns)
        assertEquals(panels[1], edited[1])
    }
}

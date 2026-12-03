package com.josxtm.visorpr.features.viewer

import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.getUnclippedBoundsInRoot
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithContentDescription
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipe
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.MainActivity
import com.josxtm.visorpr.core.NormalizedPosition
import com.josxtm.visorpr.core.GraphNode
import com.josxtm.visorpr.core.GraphSnapshot
import com.josxtm.visorpr.core.GraphEdge
import com.josxtm.visorpr.core.Evidence
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** Exercises the production Compose renderer without adding a QA mode to the APK.
 * Robolectric checks layout and interaction, not physical frame timing.
 */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "w1600dp-h1000dp-land-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class Fm1GraphCanvasTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()

    @Test fun allFourGraphsRenderAndSmallViewportKeepsSelectionAccessible() {
        val graphs = ScaleGraphFixture.sizes.associateWith(ScaleGraphFixture::create)
        val count = mutableStateOf(10)
        val small = mutableStateOf(false)
        val selected = mutableStateOf<String?>(null)
        val activity = ui.activity
        ui.runOnUiThread {
            activity.setContent {
                MaterialTheme {
                    Box(Modifier.size(if (small.value) 200.dp else 1440.dp,
                        if (small.value) 150.dp else 800.dp)) {
                        Fm1GraphCanvas(graphs.getValue(count.value),selected.value,{ selected.value = it },
                            emptyMap(),"qa","landscape",{ _,_ -> })
                    }
                }
            }
        }
        for (size in ScaleGraphFixture.sizes) {
            ui.runOnIdle { count.value = size }
            ui.waitForIdle()
            assertEquals(size,ui.onAllNodesWithContentDescription("Nodo FM1 ",substring=true).fetchSemanticsNodes().size)
            ui.onNodeWithContentDescription("Nodo FM1 qa-0").assertIsDisplayed()
            ui.onNodeWithContentDescription("Nodo FM1 qa-${size-1}").assertIsDisplayed()
        }
        ui.onNodeWithContentDescription("Nodo FM1 qa-0").performClick()
        ui.runOnIdle { assertEquals("node:qa-0",selected.value); small.value = true }
        ui.onNodeWithText("Área reducida · lista de nodos").assertIsDisplayed()
        ui.onNodeWithText("QA 1").performClick()
        ui.runOnIdle { assertEquals("node:qa-1",selected.value) }
    }

    @Test fun radarAndKnowledgeRemainIndependentInImmersiveMode() {
        val graph=GraphSnapshot("fm1:test","fixture",listOf(
            GraphNode("knowledge-radar","Knowledge Radar"),GraphNode("radar","RADAR"),GraphNode("knowledge","KNOWLEDGE")),
            listOf(GraphEdge("e","radar","knowledge","evidence",Evidence("fixture","2026-12-03T00:00:00Z"))),emptyList())
        val saved=mutableStateOf<Map<String,NormalizedPosition>>(emptyMap())
        val activity=ui.activity
        ui.runOnUiThread {
            activity.setContent {
                MaterialTheme {
                    Box(Modifier.size(1200.dp,700.dp)) {
                        Fm1GraphCanvas(graph,null,{},saved.value,"qa","landscape",
                            { id,point -> saved.value=saved.value+(id to point) },immersive=true)
                    }
                }
            }
        }
        val radar=ui.onNodeWithContentDescription("Nodo FM1 radar")
        val knowledge=ui.onNodeWithContentDescription("Nodo FM1 knowledge")
        val parent=ui.onNodeWithContentDescription("Nodo FM1 knowledge-radar")
        val before=radar.getUnclippedBoundsInRoot()
        val knowledgeBefore=knowledge.getUnclippedBoundsInRoot()
        val parentBefore=parent.getUnclippedBoundsInRoot()
        radar.performTouchInput { swipe(center,center+Offset(60f,40f),400) }
        assertNotEquals(before,radar.getUnclippedBoundsInRoot())
        assertEquals(knowledgeBefore,knowledge.getUnclippedBoundsInRoot())
        assertEquals(parentBefore,parent.getUnclippedBoundsInRoot())
        ui.runOnIdle { assertEquals(setOf("radar"),saved.value.keys) }
    }

    @Test fun dragPersistsOnlyTheMovedNodeThroughRendererRecreation() {
        val graph = ScaleGraphFixture.create(10)
        val saved = mutableStateOf<Map<String,NormalizedPosition>>(emptyMap())
        val visible = mutableStateOf(true)
        val activity = ui.activity
        ui.runOnUiThread {
            activity.setContent {
                MaterialTheme {
                    Box(Modifier.size(1440.dp,800.dp)) {
                        if (visible.value) Fm1GraphCanvas(graph,null,{},saved.value,"qa","landscape",
                            { id, point -> saved.value = saved.value + (id to point) })
                    }
                }
            }
        }
        fun bounds() = graph.nodes.associate { n ->
            n.id to ui.onNodeWithContentDescription("Nodo FM1 ${n.id}").getUnclippedBoundsInRoot()
        }
        val before = bounds()
        ui.onNodeWithContentDescription("Nodo FM1 qa-0").performTouchInput {
            swipe(center,center + Offset(70f,35f),400)
        }
        val after = bounds()
        assertNotEquals(before.getValue("qa-0"),after.getValue("qa-0"))
        assertEquals(before - "qa-0",after - "qa-0")
        ui.runOnIdle { assertEquals(setOf("qa-0"),saved.value.keys); visible.value = false }
        ui.waitForIdle()
        ui.runOnIdle { visible.value = true }
        assertEquals(after,bounds())
    }
}

package com.josxtm.visorpr.features.viewer

import androidx.compose.runtime.mutableStateOf
import com.josxtm.visorpr.core.NormalizedPosition

/**
 * Fixed identity map with a separate observable cell for every node.
 * A drag invalidates readers of that cell, not readers of a shared mutable map.
 * Viewport/snapshot changes replace this instance and cancel the old gesture.
 */
internal class NodeDragPositions(ids: List<String>) {
    init { require(ids.distinct().size == ids.size) }
    private val cells = ids.associateWith { mutableStateOf<NormalizedPosition?>(null) }

    operator fun get(id: String): NormalizedPosition? = cells.getValue(id).value
    operator fun set(id: String, point: NormalizedPosition) {
        cells.getValue(id).value = point
    }

    fun finish(id: String): NormalizedPosition? {
        val cell = cells.getValue(id)
        val point = cell.value
        cell.value = null
        return point
    }

    fun cancel(id: String) {
        cells.getValue(id).value = null
    }
}

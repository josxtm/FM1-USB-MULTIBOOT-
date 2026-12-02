package com.josxtm.visorpr.features.viewer

import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.snapshots.Snapshot
import com.josxtm.visorpr.core.NormalizedPosition

/**
 * Fixed identity map with a separate observable cell for every node.
 * A drag invalidates readers of that cell, not readers of a shared mutable map.
 * Viewport/snapshot changes replace this instance and cancel the old gesture.
 */
internal class NodeDragPositions(ids: List<String>) {
    init { require(ids.distinct().size == ids.size) }
    private val cells = ids.associateWith { mutableStateOf<NormalizedPosition?>(null) }

    // Membership changes only when a node starts or ends a drag.
    private val active = mutableStateOf<Set<String>>(emptySet())

    fun movedPositions(): Map<String, NormalizedPosition> =
        active.value.associateWith { id -> checkNotNull(cells.getValue(id).value) }

    operator fun get(id: String): NormalizedPosition? = cells.getValue(id).value
    operator fun set(id: String, point: NormalizedPosition) {
        val cell = cells.getValue(id)
        if (cell.value == null) {
            Snapshot.withMutableSnapshot {
                cell.value = point
                active.value = active.value + id
            }
        } else cell.value = point
    }

    fun finish(id: String): NormalizedPosition? {
        val cell = cells.getValue(id)
        val point = cell.value
        if (point != null) Snapshot.withMutableSnapshot {
            cell.value = null
            active.value = active.value - id
        }
        return point
    }

    fun cancel(id: String) {
        finish(id)
    }
}

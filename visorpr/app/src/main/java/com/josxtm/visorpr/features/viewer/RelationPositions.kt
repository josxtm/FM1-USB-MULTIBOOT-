package com.josxtm.visorpr.features.viewer

import android.app.Application
import androidx.compose.runtime.mutableStateMapOf
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.josxtm.visorpr.core.NormalizedPosition
import com.josxtm.visorpr.core.data.LocalDatabase
import com.josxtm.visorpr.core.data.NodePositionRow
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.launch

class RelationPositions(application: Application) : AndroidViewModel(application) {
    private val dao = LocalDatabase.get(application).positions()
    private val account = "offline-sample"
    private fun view(scope: String) = if (scope == "pr") "relations" else "relations:$scope"
    private fun key(orientation: String, scope: String) = "$scope:$orientation"
    private val writes = Channel<NodePositionRow>(Channel.UNLIMITED)
    private val layouts = mutableStateMapOf<String, Map<String, NormalizedPosition>>()
    private val warnings = mutableStateMapOf<String, String>()

    init {
        viewModelScope.launch {
            for (row in writes) {
                try {
                    dao.put(row)
                } catch (cancel: CancellationException) {
                    throw cancel
                } catch (_: Exception) {
                    warnings[key(row.orientation, if (row.view == "relations") "pr" else row.view.removePrefix("relations:"))] = "Una posición solo se ha guardado en esta sesión."
                }
            }
        }
    }

    fun layout(orientation: String, scope: String = "pr") = layouts[key(orientation,scope)]
    fun warning(orientation: String, scope: String = "pr") = warnings[key(orientation,scope)]

    suspend fun load(orientation: String, scope: String = "pr") {
        val k = key(orientation,scope)
        if (layouts.containsKey(k)) return
        layouts[k] = try {
            dao.read(account, OfflineSample.repository, view(scope), orientation)
                .associate { it.nodeId to NormalizedPosition(it.x, it.y) }
        } catch (cancel: CancellationException) {
            throw cancel
        } catch (_: Exception) {
            warnings[k] = "No se pudieron recuperar las posiciones guardadas."
            emptyMap()
        }
    }

    fun move(orientation: String, node: String, point: NormalizedPosition, scope: String = "pr") {
        val k = key(orientation,scope)
        val current = layouts[k] ?: return
        layouts[k] = current + (node to point)
        writes.trySend(NodePositionRow(account, OfflineSample.repository, view(scope), orientation, node, point.x, point.y))
    }
}

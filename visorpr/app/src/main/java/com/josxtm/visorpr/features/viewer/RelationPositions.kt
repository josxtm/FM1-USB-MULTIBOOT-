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
    private val view = "relations"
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
                    warnings[row.orientation] = "Una posición solo se ha guardado en esta sesión."
                }
            }
        }
    }

    fun layout(orientation: String) = layouts[orientation]
    fun warning(orientation: String) = warnings[orientation]

    suspend fun load(orientation: String) {
        if (layouts.containsKey(orientation)) return
        layouts[orientation] = try {
            dao.read(account, OfflineSample.repository, view, orientation)
                .associate { it.nodeId to NormalizedPosition(it.x, it.y) }
        } catch (cancel: CancellationException) {
            throw cancel
        } catch (_: Exception) {
            warnings[orientation] = "No se pudieron recuperar las posiciones guardadas."
            emptyMap()
        }
    }

    fun move(orientation: String, node: String, point: NormalizedPosition) {
        val current = layouts[orientation] ?: return
        layouts[orientation] = current + (node to point)
        writes.trySend(NodePositionRow(account, OfflineSample.repository, view, orientation, node, point.x, point.y))
    }
}

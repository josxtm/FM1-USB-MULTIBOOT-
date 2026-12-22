package io.github.josxtm.synoptik

import android.graphics.Bitmap
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.IntOffset
import kotlin.math.roundToInt
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Slider
import androidx.compose.material3.TextButton
import androidx.compose.material3.ButtonDefaults
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.zIndex
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

@Composable
internal fun ReplayControls(
    playing: Boolean, position: Long, duration: Long,
    onPlay: () -> Unit, onSeek: (Long) -> Unit,
) {
    var scrub by remember { mutableStateOf<Float?>(null) }
    Column {
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Button(onClick = onPlay, enabled = duration > 0) { Text(if (playing) "Pausar" else "Reproducir") }
            Text("${timeLabel(position)} / ${timeLabel(duration)}", style = MaterialTheme.typography.labelLarge)
        }
        Slider(
            value = scrub ?: (position.toDouble() / duration.coerceAtLeast(1)).toFloat().coerceIn(0f, 1f),
            onValueChange = { scrub = it },
            onValueChangeFinished = {
                scrub?.let { onSeek((it.toDouble() * (duration - 1)).toLong()) }
                scrub = null
            },
            enabled = duration > 0,
            modifier = Modifier.semantics { contentDescription = "Posición del vídeo" },
        )
    }
}

private fun timeLabel(milliseconds: Long): String {
    val seconds = milliseconds / 1000
    return "${seconds / 60}:${(seconds % 60).toString().padStart(2, '0')}"
}

@Composable
internal fun RegionEditor(
    frame: Bitmap, regions: List<ManualRegion>, selected: Int,
    onSelect: (Int) -> Unit, onEdit: (ManualRegion) -> Unit,
) {
    var corner by remember(selected) { mutableStateOf(0) }
    var fine by remember { mutableStateOf(false) }
    var advanced by remember { mutableStateOf(false) }
    val region = regions[selected]
    val currentRegion by rememberUpdatedState(region)
    val update by rememberUpdatedState(onEdit)
    val colors = listOf(MaterialTheme.colorScheme.primary, Color(0xffffd18a))
    val markers = listOf("↖", "↗", "↘", "↙")
    val names = listOf("Superior izquierda", "Superior derecha", "Inferior derecha", "Inferior izquierda")
    val preview = remember(frame) { frame.asImageBitmap() }

    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        regions.forEachIndexed { index, item ->
            FilterChip(selected == index, onClick = { onSelect(index) }, label = { Text("${item.id}") })
        }
    }
    Box(
        Modifier.fillMaxWidth().aspectRatio(frame.width.toFloat() / frame.height)
            .pointerInput(selected) {
                val hitRadius = 32.dp.toPx()
                var target: Int? = null
                var grabOffset = Offset.Zero
                detectDragGestures(
                    onDragStart = { touch ->
                        val coordinates = currentRegion.corners.map { Offset(it.x * size.width, it.y * size.height) }
                        target = coordinates.indices.minByOrNull { (coordinates[it] - touch).getDistance() }
                            ?.takeIf { (coordinates[it] - touch).getDistance() <= hitRadius }
                        target?.let {
                            corner = it
                            grabOffset = coordinates[it] - touch
                        }
                    },
                ) { change, _ ->
                    target?.let { index ->
                        change.consume()
                        val anchor = change.position + grabOffset
                        val relative = Point(
                            (anchor.x / size.width).coerceIn(0f, 1f),
                            (anchor.y / size.height).coerceIn(0f, 1f),
                        )
                        update(currentRegion.withCorner(index, relative))
                    }
                }
            },
    ) {
        Image(preview, "Fotograma para ajustar las esquinas", Modifier.fillMaxSize(), contentScale = ContentScale.FillBounds)
        Canvas(Modifier.fillMaxSize()) {
            val drawOrder = regions.indices.filter { it != selected } + selected
            drawOrder.forEach { index ->
                val points = regions[index].corners.map { Offset(it.x * size.width, it.y * size.height) }
                val path = Path().apply {
                    moveTo(points[0].x, points[0].y)
                    points.drop(1).forEach { lineTo(it.x, it.y) }
                    close()
                }
                val color = colors[index]
                drawPath(path, Color.Black, style = Stroke(5.dp.toPx()))
                drawPath(path, color, style = Stroke(2.dp.toPx()))
                points.forEachIndexed { pointIndex, point ->
                    val radius = if (index == selected && pointIndex == corner) 8.dp else 5.dp
                    drawCircle(Color.Black, radius.toPx() + 2.dp.toPx(), point)
                    drawCircle(color, radius.toPx(), point)
                }
            }
        }
    }
    FlowRow(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
        FilterChip(advanced, onClick = { advanced = !advanced }, label = { Text("Ajuste fino") })
        TextButton(onClick = { onEdit(region.rotated(-1)) }, contentPadding = PaddingValues(4.dp)) { Text("↶ 90°") }
        TextButton(onClick = { onEdit(region.rotated(1)) }, contentPadding = PaddingValues(4.dp)) { Text("↷ 90°") }
        Text("${region.turns * 90}°")
    }
    if (advanced) {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
        markers.forEachIndexed { index, marker ->
            FilterChip(corner == index, onClick = { corner = index }, label = { Text(marker) },
                modifier = Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp).semantics { contentDescription = names[index] })
        }
    }
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        FilterChip(fine, onClick = { fine = !fine }, label = { Text("Fino · 1 px") })
        listOf(
            Triple("←", "Mover a la izquierda", Point(-.005f, 0f)),
            Triple("↑", "Mover hacia arriba", Point(0f, -.005f)),
            Triple("↓", "Mover hacia abajo", Point(0f, .005f)),
            Triple("→", "Mover a la derecha", Point(.005f, 0f)),
        ).forEach { (arrow, label, delta) ->
            OutlinedButton(onClick = {
                val old = region.corners[corner]
                fun step(value: Float, dimension: Int) =
                    if (fine) kotlin.math.sign(value) / (dimension - 1).coerceAtLeast(1) else value
                onEdit(region.withCorner(corner, Point(
                    (old.x + step(delta.x, frame.width)).coerceIn(0f, 1f),
                    (old.y + step(delta.y, frame.height)).coerceIn(0f, 1f),
                )))
            }, modifier = Modifier.semantics { contentDescription = label }) { Text(arrow) }
        }
    }
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        FilterChip(region.mirrorX, onClick = { onEdit(region.copy(mirrorX = !region.mirrorX)) }, label = { Text("Espejo H") })
        FilterChip(region.mirrorY, onClick = { onEdit(region.copy(mirrorY = !region.mirrorY)) }, label = { Text("Espejo V") })
        OutlinedButton(onClick = { onEdit(region.copy(turns = 0, mirrorX = false, mirrorY = false)) }) { Text("Orientación 0°") }
    }
    }
    FlowRow(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
        PanelAspect.entries.forEach { aspect ->
            FilterChip(region.aspect == aspect, onClick = { onEdit(region.copy(aspect = aspect)) },
                label = { Text(aspect.label) })
        }
    }
}

internal data class Rectified(val region: ManualRegion, val image: Bitmap?, val issue: String? = null, val ratio: Float = region.aspect.ratio,
    val received: Long? = null)

internal fun List<Rectified>.expire(now: Long): List<Rectified> {
    fun stale(panel: Rectified) = panel.image != null &&
        (panel.received == null || !freshUsbFrame(now, panel.received))
    if (none(::stale)) return this
    return map { if (stale(it)) it.copy(image = null, issue = "Imagen caducada") else it }
}

@Composable
internal fun PanelPreviews(frame: Bitmap?, regions: List<ManualRegion>, sideBySide: Boolean, modifier: Modifier,
    live: List<Rectified>? = null, desktop: String? = null, locked: Boolean = false,
) {
    var results by remember { mutableStateOf<List<Rectified>>(emptyList()) }
    if (live == null) LaunchedEffect(frame, regions) {
        results = if (frame == null) emptyList() else withContext(Dispatchers.Default) {
            regions.map { region -> Rectified(region, rectify(frame, region)) }
        }
    }
    val panel: @Composable (ManualRegion, Modifier) -> Unit = { region, placement ->
        val output = (live ?: results).firstOrNull { it.region == region }
        val bitmap = if (frame == null) null else output?.image
        Column(placement, verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("Pantalla ${region.id}", style = MaterialTheme.typography.titleMedium)
            Box(
                Modifier.fillMaxWidth().aspectRatio(output?.ratio ?: region.aspect.ratio).background(Color(0xff080d11)),
                contentAlignment = Alignment.Center,
            ) {
                if (bitmap == null) {
                    Text(when {
                        frame == null -> "Sin imagen"
                        output?.issue != null -> output.issue
                        !region.isValid(frame.width, frame.height) || output != null -> "Revisa las cuatro esquinas"
                        else -> "Rectificando…"
                    }, modifier = Modifier.padding(12.dp))
                } else {
                    Image(remember(bitmap) { bitmap.asImageBitmap() }, "Recorte de pantalla ${region.id}",
                        Modifier.fillMaxSize(), contentScale = ContentScale.FillBounds)
                }
            }
        }
    }
    if (desktop != null) {
        val prefs = LocalContext.current.getSharedPreferences("desktop", 0)
        BoxWithConstraints(modifier.testTag("desktop").background(Color(0xff080d11))) {
            val w = constraints.maxWidth.coerceAtLeast(1)
            val h = constraints.maxHeight.coerceAtLeast(1)
            var front by remember(desktop) { mutableStateOf(prefs.getString("$desktop/front", null)) }
            regions.forEachIndexed { index, region ->
                val key = "$desktop/${region.id}"
                var bounds by remember(key) {
                    mutableStateOf(PanelBounds(
                        prefs.getFloat("$key/x", index * .5f),
                        prefs.getFloat("$key/y", 0f),
                        prefs.getFloat("$key/w", .5f),
                        prefs.getFloat("$key/h", .8f),
                    ))
                }
                fun gesture(resize: Boolean) = Modifier.pointerInput(key, locked, w, h, resize) {
                    if (!locked) detectDragGestures(onDragStart = { front = region.id }, onDragEnd = {
                        prefs.edit().putString("$desktop/front", region.id).putFloat("$key/x", bounds.x).putFloat("$key/y", bounds.y)
                            .putFloat("$key/w", bounds.width).putFloat("$key/h", bounds.height).apply()
                    }) { change, delta ->
                        change.consume()
                        bounds = bounds.drag(delta.x / w, delta.y / h, resize)
                    }
                }
                Box(Modifier.zIndex(if (front == region.id) 1f else 0f).offset { IntOffset((bounds.x*w).roundToInt(), (bounds.y*h).roundToInt()) }
                    .size(maxWidth * bounds.width, maxHeight * bounds.height)
                    .testTag("panel-${region.id}").background(Color(0xff141d23))) {
                    val output = (live ?: results).firstOrNull { it.region == region }
                    val image = output?.image
                    if (image != null && frame != null) {
                        Image(image.asImageBitmap(), region.id, Modifier.fillMaxSize(), contentScale = ContentScale.Fit)
                    } else Text(output?.issue ?: "Sin imagen", Modifier.align(Alignment.Center))
                    Text(region.id, Modifier.background(Color.Black))
                    if (!locked) {
                        // Siblings give the handle exclusive hit testing over the move surface.
                        Box(Modifier.matchParentSize().then(gesture(false)))
                        Text("↘", Modifier.align(Alignment.BottomEnd).size(48.dp)
                            .testTag("resize-${region.id}").background(Color.Black)
                            .then(gesture(true)).padding(8.dp))
                    }
                }
            }
        }
    } else if (sideBySide) {
        Row(modifier, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            regions.forEach { panel(it, Modifier.weight(1f)) }
        }
    } else {
        Column(modifier, verticalArrangement = Arrangement.spacedBy(12.dp)) {
            regions.forEach { panel(it, Modifier.fillMaxWidth()) }
        }
    }
}

// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import android.graphics.Bitmap
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.util.Locale

internal val Ground = Color(0xFF101719)
internal val Card = Color(0xFF182124)
internal val Divider = Color(0xFF2A3A3E)
internal val Mint = Color(0xFF8FE5CB)
internal val Ink = Color(0xFFE9F1EF)
internal val Quiet = Color(0xFFA7BAC0)
internal val Amber = Color(0xFFF3B67C)
private val Rounded = RoundedCornerShape(12.dp)
private val spaces = Arrangement.spacedBy(10.dp)

internal enum class Area(val title: String, val glyph: Int) {
    LINK("Conexión", 0), MONITOR("Monitor", 1), LCD("LCD", 2), PANEL("Controles", 3),
    FIRMWARE("Firmware", 4), LAB("Discovery Lab", 5), CATALOG("Catálogo", 6),
    REPORTS("Informes", 7), SYSEX("SysEx", 1), LINEAGE("Genealogía", 6),
    PROTOCOLS("Protocolos", 4), COMPATIBILITY("Compatibilidad", 7), CONFIG("Diagnóstico", 8)
}

@Composable
internal fun Workbench(app: MainActivity) {
    val capture by app.engine.state.collectAsState()
    val transport by app.transport.state.collectAsState()
    var page by remember { mutableStateOf(Area.LINK) }
    LaunchedEffect(page, capture.active) {
        if (page == Area.REPORTS || !capture.active) app.refreshSessions()
    }
    MaterialTheme(colorScheme = darkColorScheme(primary = Mint, secondary = Quiet, background = Ground,
        surface = Card, onSurface = Ink, surfaceVariant = Divider, onSurfaceVariant = Quiet, outline = Divider)) {
        Column(Modifier.fillMaxSize().background(Ground).windowInsetsPadding(WindowInsets.safeDrawing)) {
            BoxWithConstraints(Modifier.fillMaxWidth()) {
                val wide = maxWidth >= 950.dp
                Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(34.dp).clip(RoundedCornerShape(8.dp)).background(Mint.copy(alpha = .12f)),
                        contentAlignment = Alignment.Center) { SignalIcon(1, Mint) }
                    Column(Modifier.padding(start = 9.dp).weight(1f)) {
                        Text("FM1 ANALIZER", fontSize = 17.sp, letterSpacing = 1.sp,
                            fontWeight = FontWeight.Bold, color = Ink, maxLines = 1)
                        if (wide) Mono("v${BuildConfig.VERSION_NAME} · comp.${BuildConfig.VERSION_CODE.toString().padStart(3, '0')}")
                    }
                    StatusBadge(capture.mode, capture.mode == "RX ONLY")
                }
            }
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 11.dp),
                horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                for (tab in Area.entries) {
                    val active = tab == page
                    Row(Modifier.heightIn(min = 46.dp).clip(RoundedCornerShape(7.dp))
                        .background(if (active) Mint.copy(alpha = .13f) else Color.Transparent)
                        .clickable { page = tab }.padding(horizontal = 8.dp), verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        SignalIcon(tab.glyph, if (active) Mint else Quiet)
                        Text(tab.title, color = if (active) Mint else Quiet, fontSize = 12.sp, fontWeight = FontWeight.Medium)
                    }
                }
            }
            HorizontalDivider(Modifier.padding(top = 5.dp), color = Divider)
            if (app.busy) LinearProgressIndicator(Modifier.fillMaxWidth(), color = Mint)
            app.message?.let {
                Row(Modifier.fillMaxWidth().background(Amber.copy(alpha = .09f)).padding(start = 12.dp, end = 4.dp),
                    verticalAlignment = Alignment.CenterVertically) {
                    Small(it, Amber, Modifier.weight(1f))
                    TextButton(onClick = { app.message = null }) { Text("Cerrar aviso", fontSize = 11.sp) }
                }
            }
            BoxWithConstraints(Modifier.weight(1f).fillMaxWidth()) {
                if (maxWidth >= 1020.dp) {
                    Row(Modifier.fillMaxSize().padding(12.dp), horizontalArrangement = spaces) {
                        Column(Modifier.width(270.dp).fillMaxHeight().verticalScroll(rememberScrollState()), verticalArrangement = spaces) {
                            Section("FM-1", "LCD Y PANEL") { Faceplate(capture) }
                            Section("Estado de evidencia") {
                                Small("LCD · ${capture.lcd.wire?.title ?: "sin señal validada"}")
                                Small("Panel · ${if (capture.telemetry == null) "desconocido" else "telemetría fm1-base v2"}")
                            }
                        }
                        Box(Modifier.weight(1f).fillMaxHeight()) { Page(page, app, capture, transport) }
                        Column(Modifier.width(252.dp).fillMaxHeight().verticalScroll(rememberScrollState()), verticalArrangement = spaces) {
                            Section("Sesión") { SessionStatus(app, capture, transport) }
                            Section("Captura") {
                                Metrics(capture)
                                if (capture.active) TinyButton("Sellar y cerrar puerto") { app.transport.disconnect("Sesión sellada") }
                                TextButton(onClick = { page = Area.REPORTS }) { Text("Abrir informes") }
                            }
                        }
                    }
                } else {
                    Box(Modifier.fillMaxSize().padding(horizontal = 9.dp, vertical = 8.dp)) { Page(page, app, capture, transport) }
                }
            }
        }
    }
}

@Composable
private fun Page(page: Area, app: MainActivity, capture: CaptureState, transport: TransportState) {
    if (page == Area.MONITOR || page == Area.SYSEX) {
        key(page) { MonitorPage(capture, page == Area.SYSEX) }
        return
    }
    if (page == Area.CATALOG) {
        CatalogPage(app)
        return
    }
    key(page) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()), verticalArrangement = spaces) {
            when (page) {
                Area.LINK -> Connections(app, capture, transport)
                Area.LCD -> LcdPage(app, capture)
                Area.PANEL -> ControlsPage(app, capture)
                Area.FIRMWARE -> FirmwarePage(app)
                Area.LAB -> Laboratory(app, capture, transport)
                Area.REPORTS -> ReportsPage(app, capture)
                Area.LINEAGE -> KnowledgePage(app, KnowledgeTopic.LINEAGE)
                Area.PROTOCOLS -> KnowledgePage(app, KnowledgeTopic.PROTOCOLS)
                Area.COMPATIBILITY -> { SharedCompatibilityPanel(app); KnowledgePage(app, KnowledgeTopic.COMPATIBILITY) }
                Area.CONFIG -> Configuration()
                else -> Unit
            }
            Spacer(Modifier.height(12.dp))
        }
    }
}

@Composable
internal fun Section(title: String, tag: String = "", content: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.fillMaxWidth().clip(Rounded).background(Card).border(1.dp, Divider, Rounded).padding(12.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text(title, fontSize = 16.sp, color = Ink, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
            if (tag.isNotBlank()) Mono(tag, Mint)
        }
        content()
    }
}
@Composable
internal fun Small(value: String, color: Color = Quiet, modifier: Modifier = Modifier) {
    Text(value, modifier, color = color, fontSize = 12.sp, lineHeight = 16.sp)
}
@Composable
internal fun Mono(value: String, color: Color = Quiet, modifier: Modifier = Modifier) {
    Text(value, modifier, color = color, fontFamily = FontFamily.Monospace, fontSize = 11.sp, lineHeight = 15.sp)
}
@Composable
internal fun TinyButton(label: String, enabled: Boolean = true, action: () -> Unit) {
    OutlinedButton(onClick = action, enabled = enabled, modifier = Modifier.heightIn(min = 44.dp),
        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 4.dp)) {
        Text(label, fontSize = 12.sp, lineHeight = 15.sp)
    }
}
@Composable
internal fun StatusBadge(value: String, safe: Boolean) {
    val color = if (safe) Mint else Amber
    Row(Modifier.clip(RoundedCornerShape(5.dp)).background(color.copy(alpha = .10f)).padding(horizontal = 8.dp, vertical = 6.dp),
        horizontalArrangement = Arrangement.spacedBy(7.dp), verticalAlignment = Alignment.CenterVertically) {
        Canvas(Modifier.size(6.dp)) { drawCircle(color) }
        Text(value, color = color, fontSize = 10.sp, fontFamily = FontFamily.Monospace, maxLines = 1)
    }
}

@Composable
internal fun <T> Options(title: String, list: List<T>, label: (T) -> String, choose: (T) -> Unit) {
    var expanded by remember { mutableStateOf(false) }
    Box {
        TinyButton(title, list.isNotEmpty()) { expanded = true }
        DropdownMenu(expanded, { expanded = false }, modifier = Modifier.heightIn(max = 420.dp),
            containerColor = Card) {
            list.forEach { row ->
                DropdownMenuItem(text = { Text(label(row), fontSize = 13.sp) }, onClick = { expanded = false; choose(row) })
            }
        }
    }
}

@Composable
internal fun Metrics(c: CaptureState) {
    Mono("RX ${c.totalBytes} B · TX ${c.txBytes} B", Mint)
    Mono("${c.receivedPerSecond} B/s · ${c.captureMillis / 1000} s")
    Mono("Pérdida local ${c.lostBytes} B · ${c.droppedChunks} avisos", if (c.lostBytes != 0L) Amber else Quiet)
    Mono("Errores de encuadre ${c.malformed}")
    Mono("Retardo interno ${c.internalMicros?.let { "$it µs" } ?: "sin muestra"}")
}

@Composable
internal fun Faceplate(c: CaptureState, highlight: String? = null) {
    Column(Modifier.fillMaxWidth().clip(Rounded).background(Color(0xFF10191B)).padding(8.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp)) {
        LcdPreview(c, Modifier.align(Alignment.CenterHorizontally).fillMaxWidth(.78f).aspectRatio(1f))
        repeat(2) { row ->
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
                repeat(4) { col ->
                    val index = row * 4 + col
                    val p = c.telemetry
                    val active = highlight?.startsWith("K${index + 1} ") == true
                    val value = if (p == null) "—" else if (index == 0) p.master.toString() else "Δ${p.encoders[index - 1]}"
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Canvas(Modifier.size(27.dp)) {
                            drawCircle(if (active) Mint.copy(alpha = .40f) else Color(0xFF344649))
                            drawCircle(if (active) Mint else Divider, style = Stroke(1.dp.toPx()))
                            drawLine(Quiet, center, Offset(center.x, 5.dp.toPx()), 1.6.dp.toPx())
                        }
                        Mono("K${index + 1} $value", if (active) Mint else Quiet)
                    }
                }
            }
        }
        val labels = listOf("FX","SEL","ENV","LFO","EDIT","GLO","HOME","SAVE","ARP","SEQ","PLAY","REC")
        labels.chunked(6).forEachIndexed { row, names ->
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                names.forEachIndexed { i, name ->
                    val bit = 1 shl (row * 6 + i)
                    val p = c.telemetry
                    val active = highlight == name || p?.buttons?.and(bit)?.let { it != 0 } == true
                    val lit = p?.buttonLeds?.and(bit)?.let { it != 0 } == true
                    val dim = p?.dimButtons?.and(bit)?.let { it != 0 } == true
                    val ledColor = if (name == "PLAY" && p?.playRed == true) Color(0xFFED837B) else Mint
                    Box(Modifier.weight(1f).height(23.dp).clip(RoundedCornerShape(4.dp))
                        .background(if (active) Mint.copy(alpha = .30f) else Color(0xFF2C4143)),
                        contentAlignment = Alignment.Center) {
                        Text(name, color = if (lit) ledColor else if (dim) ledColor.copy(alpha = .65f) else Quiet, fontSize = 8.sp,
                            maxLines = 1)
                    }
                }
            }
        }
        Guide.notes.chunked(9).forEachIndexed { row, notes ->
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                notes.forEachIndexed { i, note ->
                    val bit = 1 shl (row * 9 + i)
                    val p = c.telemetry
                    val active = highlight == "KEY-$note" || p?.keys?.and(bit)?.let { it != 0 } == true ||
                        p?.keyLeds?.and(bit)?.let { it != 0 } == true
                    Box(Modifier.weight(1f).height(26.dp).clip(RoundedCornerShape(3.dp))
                        .background(if (active) Mint.copy(alpha = .4f) else Color(0xFF29494A)),
                        contentAlignment = Alignment.BottomCenter) {
                        Text(note, color = Ink, fontSize = 7.sp,
                            modifier = Modifier.padding(bottom = 2.dp), maxLines = 1)
                    }
                }
            }
        }
    }
}

@Composable
internal fun LcdPreview(c: CaptureState, modifier: Modifier = Modifier, showRegion: Boolean = false) {
    val pixels = c.pixels
    val image by produceState<androidx.compose.ui.graphics.ImageBitmap?>(null, pixels) {
        value = withContext(Dispatchers.Default) {
            pixels?.let { Bitmap.createBitmap(it, 240, 240, Bitmap.Config.ARGB_8888).asImageBitmap() }
        }
    }
    Box(modifier.clip(RoundedCornerShape(7.dp)).background(Color(0xFF080D0E))
        .border(2.dp, Color(0xFF263C42), RoundedCornerShape(7.dp)).testTag("lcd"), contentAlignment = Alignment.Center) {
        val view = image
        if (view != null) {
            Canvas(Modifier.fillMaxSize().padding(4.dp)) {
                drawImage(view, dstSize = IntSize(size.width.toInt(), size.height.toInt()), filterQuality = FilterQuality.None)
                if (showRegion) c.lcd.lastRegion?.let { r ->
                    drawRect(Mint, Offset(r.x * size.width / 240, r.y * size.height / 240),
                        Size(r.w * size.width / 240, r.h * size.height / 240), style = Stroke(1.dp.toPx()))
                }
            }
        } else {
            Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(7.dp)) {
                SignalIcon(2, Quiet)
                Mono("SIN SEÑAL LCD")
                Mono("240 × 240 · RGB565")
            }
        }
    }
}

@Composable
private fun MonitorPage(c: CaptureState, onlySysEx: Boolean = false) {
    var kind by remember { mutableStateOf(if (onlySysEx) MidiType.SYSEX else null) }
    var hideClock by remember { mutableStateOf(true) }
    var paused by remember { mutableStateOf(false) }
    var freeze by remember { mutableStateOf(emptyList<MidiEvent>()) }
    var needle by remember { mutableStateOf("") }
    var aggregate by remember { mutableStateOf(false) }
    var comparison by remember { mutableStateOf<SysExComparison?>(null) }
    val scope = rememberCoroutineScope()
    val source = if (paused) freeze else c.events
    val result = remember(source, kind, hideClock, needle, aggregate) {
        val match = needle.trim().replace(" ", "").uppercase(Locale.ROOT)
        val rows = source.filter { (kind == null || it.type == kind) &&
            (!hideClock || it.type != MidiType.CLOCK) &&
            (match.isEmpty() || it.hex.replace(" ", "").contains(match)) }
        if (!aggregate) rows.map { it to 1 } else {
            val clusters = mutableListOf<Pair<MidiEvent,Int>>()
            for (item in rows) {
                val prior = clusters.lastOrNull()
                if (prior != null && prior.first.direction == item.direction && prior.first.bytes.contentEquals(item.bytes))
                    clusters[clusters.lastIndex] = prior.first to prior.second + 1
                else clusters.add(item to 1)
            }
            clusters
        }
    }
    Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Section("Monitor MIDI", if (paused) "VISTA EN PAUSA" else "FLUJO EN VIVO") {
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                TinyButton(if (paused) "Reanudar vista" else "Pausar vista") {
                    if (!paused) freeze = c.events
                    paused = !paused
                }
                Options(kind?.label ?: "Todos los tipos", listOf<MidiType?>(null) + MidiType.entries,
                    { it?.label ?: "Todos los tipos" }) { kind = it }
            }
            OutlinedTextField(needle, { needle = it.filter { ch -> ch.isDigit() || ch.lowercaseChar() in 'a'..'f' || ch == ' ' }.take(64) },
                modifier = Modifier.fillMaxWidth(), label = { Text("Buscar bytes HEX") }, singleLine = true)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(hideClock, { hideClock = !hideClock }, label = { Text("Ocultar Clock", fontSize = 11.sp) })
                FilterChip(aggregate, { aggregate = !aggregate }, label = { Text("Agrupar iguales", fontSize = 11.sp) })
            }
            if (kind == MidiType.SYSEX) {
                TinyButton("Comparar cabeceras y campos", source.count { it.type == MidiType.SYSEX } > 0) {
                    val samples = source.asReversed().filter { it.type == MidiType.SYSEX && it.direction == Direction.RX }.map(MidiEvent::bytes)
                    scope.launch { comparison = withContext(Dispatchers.Default) { compareSysex(samples) } }
                }
                comparison?.let {
                    Small("${it.count} muestras de ${it.length} B · posiciones base 0")
                    Mono("Constantes ${it.constants.take(24)} · variables ${it.variables.take(24)}")
                    Mono("Contador probable ${it.counters} · ${it.checksum ?: "checksum desconocido"}")
                    Mono("Frecuencias ${it.histogram.map { (b,n) -> "%02X".format(b) + "×" + n }}")
                }
            }
            Mono("${c.meta?.transport ?: "Sin puerto"} · ${result.size} filas visibles · Clock en registro ${c.counts[MidiType.CLOCK] ?: 0}")
        }
        if (result.isEmpty()) Section("Sin eventos en esta vista") { Small("Abre un puerto MIDI o reproduce una sesión desde Informes.") }
        else LazyColumn(Modifier.weight(1f).clip(Rounded).background(Card), contentPadding = PaddingValues(8.dp)) {
            items(result) { (item, count) ->
                Column(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
                    val ms = "%.3f".format(Locale.ROOT, item.nanos / 1_000_000.0)
                    Mono("${item.direction} · $ms ms · ${item.type.label}${if (count > 1) " ×$count" else ""}",
                        if (item.direction == Direction.RX) Mint else Amber)
                    Small("${item.channel?.let { "CH $it · " } ?: ""}${item.interpretation}")
                    Text(item.bytes.hex(96) + if (item.bytes.size > 96) " …" else "", color = Quiet,
                        maxLines = 3, overflow = TextOverflow.Ellipsis, fontFamily = FontFamily.Monospace, fontSize = 11.sp)
                }
                HorizontalDivider(color = Divider)
            }
        }
    }
}

@Composable
private fun SignalIcon(n: Int, color: Color) {
    Canvas(Modifier.size(17.dp)) {
        val u = size.width / 20
        fun path(points: List<Pair<Int,Int>>) {
            points.zipWithNext().forEach { (a,b) -> drawLine(color, Offset(a.first*u,a.second*u), Offset(b.first*u,b.second*u), u*1.45f) }
        }
        fun box(x: Int, y: Int, w: Int, h: Int) = drawRect(color, Offset(x*u,y*u), Size(w*u,h*u), style=Stroke(u*1.45f))
        when (n) {
            0 -> { path(listOf(10 to 17,10 to 2,7 to 5,10 to 2,13 to 5)); path(listOf(10 to 13,5 to 9,5 to 6)); path(listOf(10 to 11,15 to 8,15 to 5)) }
            1 -> path(listOf(1 to 11,5 to 11,8 to 4,12 to 17,15 to 10,19 to 10))
            2 -> { box(2,3,16,12); path(listOf(10 to 15,10 to 18,6 to 18,14 to 18)) }
            3 -> for (i in 0..2) { path(listOf(3 to (4+i*6),17 to (4+i*6))); drawCircle(color,u*1.6f,Offset((6+i*4)*u,(4+i*6)*u)) }
            4 -> { box(5,5,10,10); for(i in 0..2) { val q=6+i*4; path(listOf(q to 2,q to 5)); path(listOf(q to 15,q to 18)) } }
            5 -> path(listOf(7 to 2,13 to 2,12 to 2,12 to 8,17 to 16,16 to 18,4 to 18,3 to 16,8 to 8,8 to 2))
            6 -> { box(3,3,14,14); path(listOf(7 to 3,7 to 16)); path(listOf(11 to 3,11 to 16)) }
            7 -> { box(4,2,12,16); for(i in 0..2) path(listOf(7 to (6+i*4),13 to (6+i*4))) }
            else -> { drawCircle(color,7*u,style=Stroke(u*1.45f)); drawCircle(color,2*u,style=Stroke(u*1.45f)) }
        }
    }
}

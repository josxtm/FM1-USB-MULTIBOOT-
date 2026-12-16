// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.josxtm.fm1screen.protocol.Wire
import java.io.File
import java.util.Locale

@Composable
internal fun SessionStatus(app: MainActivity, capture: CaptureState, transport: TransportState) {
    StatusBadge(transport.link ?: if (capture.mode == "OFFLINE") "OFFLINE" else "SIN PUERTO", transport.link != null)
    Small(transport.detail)
    Small("Declarado · ${capture.meta?.declared?.takeIf(String::isNotBlank) ?: app.declared?.name ?: "desconocido"}")
    Small("Identidad recibida · ${capture.identity ?: "desconocida"}")
    Small("Origen · ${capture.meta?.origin ?: "sin sesión"}")
    Small(capture.notice, if (capture.lostBytes > 0) Amber else Quiet)
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun Connections(app: MainActivity, capture: CaptureState, transport: TransportState) {
    Section("Conexión del instrumento", "USB / BLE") {
        SessionStatus(app, capture, transport)
        Options(app.declared?.name ?: "Declarar firmware", listOf<FirmwareEntry?>(null) + app.catalog,
            { it?.let { row -> "${row.name} ${row.version}".trim() } ?: "Desconocido" }, app::choose)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            TinyButton("Actualizar puertos") { app.transport.refresh() }
            if (capture.active) TinyButton("Cerrar y sellar") { app.transport.disconnect("Sesión sellada por el operador") }
        }
    }
    Section("Puertos Android MIDI") {
        if (transport.midi.isEmpty()) Small("Conecta el FM-1 por USB-C OTG o abre un dispositivo BLE MIDI.")
        transport.midi.forEach { port ->
            TinyButton(port.title) { app.transport.connect(port, app.declared?.let { "${it.name} ${it.version}".trim() }.orEmpty()) }
            Mono("OUT ${port.number} · ${port.inputCount} puerto(s) IN del instrumento")
        }
        Small("Si Android informa que el puerto está ocupado, cierra FM1 SCREEN u otro visor.", Quiet)
    }
    Section("Inspector USB", "DESCRIPTORES") {
        var usbId by remember { mutableStateOf<Int?>(null) }
        var serial by remember { mutableStateOf<String?>(null) }
        if (transport.usb.isEmpty()) Small("Ningún dispositivo USB Host enumerado.")
        else Options("Elegir dispositivo USB", transport.usb, { "${it.name} · ${it.document.optString("vid")}:${it.document.optString("pid")}" }) {
            usbId = it.id
            serial = null
        }
        val device = transport.usb.firstOrNull { it.id == usbId }
        device?.let {
            Small("${it.name} · ${it.document.optString("vid")}:${it.document.optString("pid")}", Mint)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                TinyButton(if (it.permission) "Leer descriptor bruto" else "Conceder permiso USB") {
                    if (it.permission) app.transport.inspectUsb(it.id) else app.transport.requestUsb(it.id)
                }
                TinyButton("Mostrar serie local", it.permission) { serial = app.transport.localSerial(it.id) ?: "Sin serie" }
            }
            serial?.let { s -> Mono("Serie local · $s") }
            Mono(it.document.toString(2))
        }
    }
    Section("Inspector Bluetooth", "BLE MIDI") {
        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            TinyButton(if (transport.scanning) "Detener escaneo" else "Buscar BLE MIDI") {
                if (transport.scanning) app.transport.stopScan() else app.scan()
            }
        }
        transport.ble.forEach { peer ->
            Small("${peer.title} · RSSI ${peer.rssi} dBm", Mint)
            Mono(peer.uuids.joinToString().ifBlank { "El anuncio no trae un UUID legible" })
            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                TinyButton("Escuchar ${peer.title}") { app.transport.connectBle(peer.key, app.declared?.name.orEmpty()) }
                TinyButton("Ver UUID y características") { app.transport.inspectBle(peer.key) }
            }
        }
        transport.bleServices?.let { Mono(it) }
        Small("El escaneo busca el servicio BLE MIDI estándar. GATT permite inventariar los servicios anunciados por el dispositivo seleccionado.")
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun LcdPage(app: MainActivity, state: CaptureState) {
    var showRegion by rememberSaveable { mutableStateOf(true) }
    val available = state.pixels != null
    Section("Analizador LCD", "240 × 240") {
        Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
            LcdPreview(state, Modifier.widthIn(max = 410.dp).fillMaxWidth().aspectRatio(1f), showRegion)
        }
        Mono("Protocolo ${state.lcd.wire?.title ?: "sin validar"} · RGB565")
        Mono("Cobertura ${state.lcd.coverage} / 57.600 · ${state.lcd.complete} coberturas completas")
        Mono("Bloques ${state.lcd.patches} · ${state.blocksPerSecond}/s · ${state.lcd.lastMessageBytes} B · ${state.lcd.lastFragments} fragmentos")
        Mono(if (state.lcd.wire == Wire.BIG2) "FPS por SYNC ${state.syncsPerSecond}" else "FPS de origen sin marca verificable")
        Mono(if (state.lcd.wire == Wire.BASE) "Huecos de secuencia ${state.lcd.sequenceMissing}" else "Huecos de secuencia no medibles")
        Mono("Errores de protocolo ${state.lcd.malformed} · Cadencia TX observada ${state.cadenceMillis?.let { "$it ms" } ?: "—"}")
        Metrics(state)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            FilterChip(showRegion, { showRegion = !showRegion }, label = { Text("Última región", fontSize = 11.sp) })
            TinyButton("Guardar imagen LCD", available) { state.pixels?.let(app::exportPng) }
            TinyButton("Marcar fotograma", available) { app.reference = state.pixels }
            TinyButton("Comparar fotogramas", available && app.reference != null) { state.pixels?.let(app::compareLcd) }
        }
        app.diff?.let { Small(it, Mint) }
        if (state.lcd.coverage in 1..57_599) Small("Cobertura parcial · conserva píxeles anteriores hasta observar cada región.", Amber)
    }
    Section("Perfil para FM1 SCREEN") {
        Small("Exporta evidencia experimental sin mapeos, descriptores habilitantes ni comandos.")
        TinyButton("Exportar perfil experimental", available && state.lcd.wire != null) { app.profile(state) }
        TinyButton("Exportar evidencia de protocolo", available && state.lcd.wire != null) { app.exportDiscovery(state) }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun ControlsPage(app: MainActivity, capture: CaptureState) {
    var extensive by rememberSaveable { mutableStateOf(false) }
    var index by rememberSaveable { mutableIntStateOf(0) }
    var confirmation by rememberSaveable { mutableStateOf("") }
    var paused by rememberSaveable { mutableStateOf(false) }
    val steps = remember(extensive) { Guide.steps(extensive) }
    val move = steps[index.coerceIn(0, steps.lastIndex)]
    Section("Asistente de controles", if (extensive) "EXHAUSTIVO" else "RÁPIDO") {
        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            FilterChip(!extensive, { extensive = false; index = 0 }, label = { Text("Rápido") })
            FilterChip(extensive, { extensive = true; index = 0 }, label = { Text("Exhaustivo") })
        }
        Mono("${index + 1}/${steps.size} · ${move.key}", Mint)
        Text(move.instruction, color = Ink)
        Small("Si una combinación o un modo es desconocido, omite el paso. El asistente no envía acciones de panel.")
        if (move.observableOnly) Small("Confirmación visual del operador", Amber)
        if (capture.trial != null) StatusBadge("OBSERVANDO ${capture.trialRemaining / 1000.0} s", true)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
            val measuring = capture.trial != null
            TinyButton("Registrar intervalo", capture.active && !measuring && !paused) { app.engine.guide(move) }
            TinyButton(if (paused) "Continuar guía" else "Pausar guía", !measuring) { paused = !paused }
            TinyButton("Anterior", index > 0 && !measuring) { index--; confirmation = "" }
            TinyButton("Siguiente / omitir", index < steps.lastIndex && !measuring) { index++; confirmation = "" }
        }
        if (capture.results.isNotEmpty()) {
            val last = capture.results.last()
            Small("Último intervalo ${last.key} · ${last.evidence.elapsedMs} ms · ${last.evidence.events.values.sum()} eventos")
            if (last.evidence.missing) Small("Intervalo discontinuo", Amber)
            OutlinedTextField(confirmation, { confirmation = it.take(180) }, label = { Text("Observación física y secuenciador") },
                modifier = Modifier.fillMaxWidth(), maxLines = 2)
            TinyButton("Confirmar observación", capture.active && confirmation.isNotBlank()) { app.engine.confirm(confirmation) }
        }
    }
    Section("Panel observado") {
        Faceplate(capture, move.key)
        Small(when {
            capture.telemetry != null -> "Telemetría recibida · fm1-base v2. Δ representa pasos relativos."
            else -> "Sin estado físico verificado. El resaltado indica el paso guiado."
        })
    }
    Section("Correlaciones con la línea base") {
        if (capture.correlations.isEmpty()) Small("Registra una línea base y repite el mismo paso para contrastar hipótesis.")
        capture.correlations.forEach { result ->
            Mono("${result.signature} · +${"%.2f".format(Locale.ROOT, result.rateOverBaseline)}/s", Mint)
            Small(result.level)
        }
        if (capture.results.isNotEmpty()) Mono("${capture.results.size} intervalos guardados")
        val saved = app.files.filter { it.resolve("CONTROL-TESTS.json").isFile && it != capture.file }
        if (capture.active && saved.isNotEmpty()) Options("Retomar una guía guardada", saved, { it.name.take(12) }) {
            app.engine.restoreGuide(it)
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun Laboratory(app: MainActivity, state: CaptureState, transport: TransportState) {
    var request by remember { mutableStateOf<Request?>(null) }
    var authorize by remember { mutableStateOf(false) }
    val problem = findings(transport.usb.isNotEmpty() || transport.midi.isNotEmpty() || transport.ble.isNotEmpty(),
        state.active, state.mode == "OFFLINE", state.identity, state.counts[MidiType.SYSEX] ?: 0,
        state.droppedChunks, state.lcd, state.discovery)
    Section("Discovery Lab", state.mode) {
        Small("Recepción compatible con Big Screen V1, V2 y fm1-base. El ensayo activo se ofrece para el candidato USB Atlatl.")
        TinyButton("Iniciar protocolo guiado", state.active && state.eligible && state.windowMs == 0L &&
            state.discovery !in setOf(DiscoverySession.Stage.IDENTIFYING, DiscoverySession.Stage.START_PENDING)) { authorize = true }
        if (state.active && (state.windowMs > 0 || state.discovery in setOf(DiscoverySession.Stage.IDENTIFYING, DiscoverySession.Stage.START_PENDING))) {
            TinyButton("Cancelar detección") { app.engine.cancelWindow() }
        }
        val stage = when (state.discovery) {
            DiscoverySession.Stage.IDLE -> "Escucha pasiva"
            DiscoverySession.Stage.IDENTIFYING -> "Esperando respuesta INFO"
            DiscoverySession.Stage.START_PENDING -> "Identidad recibida · respetando intervalo mínimo TX"
            DiscoverySession.Stage.WAITING_LCD -> "Esperando cuadro LCD"
            DiscoverySession.Stage.PARTIAL -> "Reconstruyendo framebuffer"
            DiscoverySession.Stage.STREAMING -> "Flujo LCD establecido"
            DiscoverySession.Stage.RECOVERING -> "Un repintado tras falta de datos o discontinuidad"
            DiscoverySession.Stage.RECOVERED -> "Cobertura recuperada"
            DiscoverySession.Stage.RECOVERY_LOST -> "Nueva discontinuidad · recuperación automática agotada"
            DiscoverySession.Stage.IDENTITY_TIMEOUT -> "Expiró la espera de la identidad"
            DiscoverySession.Stage.LCD_TIMEOUT -> "Expiró la espera de un cuadro completo"
            DiscoverySession.Stage.EXPIRED -> "Ventana de diagnóstico terminada"
            DiscoverySession.Stage.CANCELLED -> "Renovaciones canceladas"
            DiscoverySession.Stage.PORT_ERROR -> "No se pudo continuar la negociación"
        }
        Mono(stage, Mint)
        problem.forEach { Small(it.label) }
    }
    if (authorize) AlertDialog(
        onDismissRequest = { authorize = false },
        title = { Text("Autorizar ensayo Atlatl") },
        text = { Text("Consulta INFO. Si devuelve FELUCCA v1.2.5, inicia Big Screen V1 durante hasta 90 segundos. Permite una sola recuperación y puede cancelarse en cualquier momento.") },
        confirmButton = { TextButton(onClick = { authorize = false; app.engine.discover() }) { Text("Autorizar ensayo") } },
        dismissButton = { TextButton(onClick = { authorize = false }) { Text("Cancelar") } },
    )
    Section("Consultas documentadas") {
        StatusBadge(state.mode, state.mode == "RX ONLY")
        Small("Solo candidatos USB Hegelton Instruments Felucca 1209:0001. Un catálogo importado no concede permisos de envío.")
        Small("INFO valida una respuesta declarada FELUCCA v1.2.5. La ventana LCD requiere una segunda autorización y expira a los 90 segundos.")
        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            TinyButton("Consultar INFO", state.eligible && state.active) { request = Request.INFO }
            TinyButton("Abrir ventana LCD", state.confirmed && state.windowMs == 0L) { request = Request.START }
            TinyButton("Solicitar cuadro completo", state.windowMs > 0L) { request = Request.FULL }
            TinyButton("Consultar nombre de sonido", state.confirmed) { request = Request.SOUND }
            if (state.windowMs > 0L) TinyButton("Terminar renovaciones") { app.engine.cancelWindow() }
        }
        Small(state.notice)
    }
    request?.let { op ->
        val label = when (op) {
            Request.INFO -> "consulta de identidad INFO"
            Request.START -> "inicio de mirroring y renovaciones durante hasta 90 segundos"
            Request.FULL -> "repintado completo del LCD"
            Request.SOUND -> "consulta del nombre de sonido"
            Request.RENEW -> "renovación"
        }
        AlertDialog(onDismissRequest = { request = null }, title = { Text("Autorizar $label") },
            text = { Text("El envío documentado se registrará en TX. La aplicación vuelve a RX ONLY al terminar la ventana.") },
            confirmButton = { TextButton(onClick = { request = null; app.engine.send(op) }) { Text("Autorizar envío") } },
            dismissButton = { TextButton(onClick = { request = null }) { Text("Cancelar") } })
    }
    if (state.notes.isNotEmpty()) Section("Observaciones importadas") {
        state.notes.take(16).forEach { Mono(it) }
    }
    Section("Método de investigación") {
        Small("Activa una captura, registra reposo y repite una sola acción. Compara patrones en Monitor y confirma el origen antes de exportar un perfil.")
        Small("HYP-1 permanece pasivo. Las secuencias MIDI y los cambios del LCD son observaciones separadas del estado físico.")
    }
}

@Composable
internal fun FirmwarePage(app: MainActivity) {
    Section("Inspector de archivos", "SOLO LECTURA") {
        TinyButton("Importar archivo", !app.busy, app::selectFirmware)
        Small("FWSC, BIN, FW, Intel HEX, ZIP, JSON, fuente o documentación. Límite de 40 MiB. Se inspeccionan como datos.")
    }
    app.firmware?.let { f ->
        Section(f.name) {
            Mono("${f.size} B · ${f.format}", Mint)
            f.packageIdentity?.let { Mono("Identidad declarada por el paquete · $it", Mint) }
            Mono("SHA-256 ${f.hash}")
            Mono("Cabecera ${f.header}")
            app.versionComparison?.let { Small(it, Mint) }
        }
        Section("Entropía por región", "0–8 BIT/B") {
            Canvas(Modifier.fillMaxWidth().height(85.dp)) {
                val dx = size.width / f.entropy.size.coerceAtLeast(1)
                f.entropy.forEachIndexed { i, h ->
                    val v = (size.height * h / 8).toFloat()
                    drawRect(Mint, Offset(dx * i, size.height - v), Size((dx - 2).coerceAtLeast(1f), v))
                }
            }
            Small("Un valor alto puede corresponder a compresión, cifrado u otros datos. Requiere evidencia independiente.")
        }
        if (f.entries.isNotEmpty()) Section("Entradas ZIP") { f.entries.take(80).forEach { Mono(it) } }
        Section("Cadenas de interés") {
            if (f.strings.isEmpty()) Small("No se encontraron cadenas asociadas a los términos examinados.")
            f.strings.forEach { Mono(it) }
        }
    }
}

@Composable
internal fun CatalogPage(app: MainActivity) {
    var search by rememberSaveable { mutableStateOf("") }
    var documents by rememberSaveable { mutableStateOf(false) }
    Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Section("Catálogo de firmwares", "ESQUEMA 1") {
            OutlinedTextField(search, { search = it.take(100) }, modifier = Modifier.fillMaxWidth(),
                singleLine = true, label = { Text("Buscar nombre, familia o versión") })
            Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                TinyButton("Importar CSV / JSON", !app.busy, app::selectCatalog)
                TinyButton("Guardar catálogo", !app.busy, app::exportCatalog)
            }
            TinyButton(if (documents) "Ver catálogo técnico" else "Ver referencias CHOA / CHOCOR") { documents = !documents }
            if (documents) TinyButton("Importar índice documental", !app.busy, app::selectDocumentary)
            Mono("${app.catalog.size} filas · ${app.catalog.map { it.id }.distinct().size} identidades")
        }
        if (documents) {
            val references = remember(app.documentary, search) {
                app.documentary.filter { "${it.name} ${it.version} ${it.module}".contains(search, true) }
            }
            LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                item { Small("Referencias documentales · sin verificación física ni autorización TX. ${references.size} resultados.") }
                items(references) { ref ->
                    Section(ref.name) {
                        Mono("${ref.version} · ${ref.module}", Mint)
                        Small("Verificación · ${ref.verification}")
                        Mono(ref.source)
                        Small("${ref.batch} · ${ref.date}")
                    }
                }
            }
            return@Column
        }
        val shown = remember(app.catalog, search) { app.catalog.filter {
            (it.name + " " + it.family + " " + it.version).contains(search, true)
        } }
        LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(7.dp)) {
            items(shown) { f ->
                Section(f.name) {
                    Mono("${f.version.ifBlank { "versión sin confirmar" }} · ${f.family.ifBlank { "familia desconocida" }}", Mint)
                    Small(f.evidence.ifBlank { "Sin evidencia" })
                    f.author.takeIf(String::isNotBlank)?.let { Small("Autor · $it") }
                    f.limits.takeIf(String::isNotBlank)?.let { Small(it) }
                    if (f.usb.isNotBlank() || f.ble.isNotBlank()) Mono("USB ${f.usb.ifBlank { "—" }} · BLE ${f.ble.ifBlank { "—" }}")
                    if (f.sha.isNotBlank()) Mono("SHA-256 ${f.sha}")
                    if (f.source.isNotBlank()) Mono(f.source)
                    if (f.reviewed.isNotBlank()) Mono("Revisión ${f.reviewed}")
                    TinyButton(if (app.declared == f) "Firmware declarado" else "Declarar para próxima sesión") { app.choose(f) }
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun ReportsPage(app: MainActivity, c: CaptureState) {
    var delete by remember { mutableStateOf<File?>(null) }
    Section("Registro y reproducción") {
        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            TinyButton("Importar sesión ZIP", !app.busy, app::selectArchive)
            TinyButton("Importar captura o diagnóstico", !app.busy, app::selectArchive)
            TinyButton("Actualizar sesiones", action = app::refreshSessions)
            if (c.active) TinyButton("Sellar sesión") { app.transport.disconnect("Sesión sellada") }
        }
        Options("Elegir sesión", app.files, { f -> f.name.take(12) }) { app.selectedSession = it }
        val session = app.selectedSession
        if (session != null) {
            Mono(session.name)
            val sealed = !c.active || c.file != session
            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                TinyButton("Reproducir", sealed) { app.replay(session) }
                TinyButton("Exportar ZIP", sealed && !app.busy) { app.exportSession(session, false) }
                TinyButton("ZIP reducido", sealed && !app.busy) { app.exportSession(session, true) }
                TinyButton("Resumen Markdown", sealed && !app.busy) { app.exportReport(session) }
                TinyButton("Marcar como referencia", sealed) { app.baselineSession = session }
                TinyButton("Comparar sesiones", sealed && app.baselineSession != null && app.baselineSession != session) {
                    app.baselineSession?.let { app.compare(it, session) }
                }
                TinyButton("Eliminar sesión", sealed && !c.replaying) { delete = session }
            }
        }
        if (c.replaying) TinyButton("Detener reproducción") { app.engine.stop("Reproducción cancelada") }
        if (app.files.isEmpty()) Small("Sin sesiones locales. Abre un puerto MIDI o importa un registro verificado.")
        app.comparison?.let { Mono(it, Mint) }
    }
    c.meta?.let { Section("Sesión visible", it.id.take(8)) { Metrics(c); Small(c.notice) } }
    delete?.let { f ->
        AlertDialog(onDismissRequest = { delete = null }, title = { Text("Eliminar sesión local") },
            text = { Text("Se borrarán el registro y los resultados de ${f.name.take(12)} de este dispositivo.") },
            confirmButton = { TextButton(onClick = { delete = null; app.delete(f) }) { Text("Eliminar") } },
            dismissButton = { TextButton(onClick = { delete = null }) { Text("Cancelar") } })
    }
}

@Composable
internal fun Configuration() {
    Section("FM1 ANALIZER", "${BuildConfig.VERSION_NAME} / ${BuildConfig.VERSION_CODE.toString().padStart(3, '0')}") {
        Small("Android 10+. Almacenamiento privado y acceso a archivos mediante el selector de Android.")
        Mono("16 MiB por sesión · 160 MiB para registros RAW locales")
        Mono("192 elementos de entrada · 360 eventos recientes en pantalla")
        Small("El reloj se expresa en tiempo monotónico relativo. Las métricas internas empiezan cuando Android entrega el fragmento.")
        Small("Software GPL-3.0-only. Decodificadores reutilizados de FM1 SCREEN 027 con sus atribuciones.")
    }
}


@Composable
internal fun KnowledgePage(app: MainActivity, topic: KnowledgeTopic) {
    val entries = app.evidence[topic].orEmpty()
    Section(topic.heading, "${entries.size} REGISTROS") {
        val description = when (topic) {
            KnowledgeTopic.LINEAGE -> "Las relaciones de código y las capacidades MIDI se registran por separado."
            KnowledgeTopic.PROTOCOLS -> "Formatos observados y alcance de la validación."
            KnowledgeTopic.COMPATIBILITY -> "Cada registro indica el firmware, la revisión y la aplicación que aporta evidencia."
        }
        Small(description)
        if (topic == KnowledgeTopic.COMPATIBILITY) TinyButton("Exportar CSV", entries.isNotEmpty(), app::exportEvidenceCsv)
    }
    entries.forEach { item ->
        Section(item.title, item.status) {
            if (item.scope.isNotEmpty()) Mono(item.scope, Mint)
            if (item.detail.isNotEmpty()) Small(item.detail)
            if (item.url.isNotEmpty()) androidx.compose.foundation.text.selection.SelectionContainer { Mono(item.url, Quiet) }
        }
    }
}

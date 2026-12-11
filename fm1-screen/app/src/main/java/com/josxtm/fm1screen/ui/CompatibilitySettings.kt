// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1screen.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.OutlinedTextField
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import com.josxtm.fm1compatibility.CompatibilityState
import com.josxtm.fm1compatibility.Firmware
import com.josxtm.fm1compatibility.ResultStatus
import com.josxtm.fm1screen.BuildConfig
import com.josxtm.fm1screen.MainActivity
import java.time.Instant
import java.util.UUID

@Composable
internal fun CompatibilitySettings(app: MainActivity) {
    val store = app.compatibility
    var state by remember { mutableStateOf(CompatibilityState()) }
    DisposableEffect(store) {
        val stop = store.observe { state = it }
        onDispose(stop)
    }
    val export = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) {
        if (it != null) store.exportPending(it)
    }
    val import = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) {
        if (it != null) store.importPending(it)
    }
    var query by rememberSaveable { mutableStateOf("") }
    var filter by rememberSaveable { mutableStateOf("") }
    var selected by rememberSaveable { mutableStateOf("") }
    var history by rememberSaveable { mutableStateOf(false) }
    var form by rememberSaveable { mutableStateOf(false) }
    val sorted = remember(state) {
        (state.synced.map { it.row } + state.data.screen + state.pending.map { it.row })
            .distinctBy { it[0] }.sortedByDescending { Instant.parse(it[1]) }
    }

    TextInput("Buscar firmware", query) { query = it }
    Disclosure("Filtrar estado LCD") {
        Action("Todos") { filter = "" }
        ResultStatus.entries.forEach { result -> Action(result.label) { filter = result.wireValue } }
    }
    if (filter.isNotEmpty()) Note("Filtro · ${ResultStatus.from(filter).label}")
    val matching = state.data.catalog.filter { fw ->
        val text = listOf(fw.name, fw.id, fw.version, fw.family, fw.parent).joinToString(" ")
        text.contains(query.trim(), ignoreCase = true) &&
            (filter.isEmpty() || ResultStatus.from(latestFor(fw, sorted)?.get(5).orEmpty()).wireValue == filter)
    }
    val chosen = state.data.catalog.firstOrNull { it.id == selected }
    ChoiceMenu("Seleccionar firmware", chosen?.name ?: "Elegir · ${matching.size}", matching, { firmware ->
        firmware.name + firmware.version.takeIf { it.isNotBlank() }?.let { " · $it" }.orEmpty()
    }) { firmware ->
        selected = firmware.id
        history = false
        form = false
    }
    if (chosen != null) {
        Caption(chosen.name)
        Note("Versión · ${chosen.version.ifBlank { "Sin versión en catálogo" }}")
        Note("Familia · ${chosen.family.ifBlank { "Sin clasificar" }} · Padre · ${chosen.parent.ifBlank { "Sin datos" }}")
        val results = sorted.filter { it[2] == chosen.id }
        val latest = latestFor(chosen, results)
        val status = ResultStatus.from(latest?.get(5).orEmpty())
        val testedVersion = latest?.let { " · v${it[3]}" }.orEmpty()
        Note("LCD · ${status.label}$testedVersion", status.color)
        Note(latest?.let { "Última prueba · ${it[3]} · ${it[1]}" } ?: "Sin pruebas registradas")
        Action("VALIDAR FIRMWARE") { form = !form }
        if (form) androidx.compose.runtime.key(chosen.id) {
            ValidationForm(app, chosen) { row ->
                store.save(row)
                form = false
            }
        }
        Action("VER HISTORIAL") { history = !history }
        if (history) {
            results.take(50).forEach { row ->
                val pending = state.pending.any { it.id == row[0] }
                val local = if (pending) "Pendiente de sincronizar" else "Registro sincronizado"
                Note("${row[1]} · v${row[3]} · LCD ${ResultStatus.from(row[5]).label} · $local")
                Note("Build ${row[4]} · ${row[6]} · ${row[7]}${row[8].takeIf { it.isNotBlank() }?.let { " · $it FPS" }.orEmpty()}")
                Note("Knobs ${ResultStatus.from(row[9]).label} · Botones ${ResultStatus.from(row[10]).label} · LEDs ${ResultStatus.from(row[11]).label}")
                if (row[12].isNotBlank()) Note(row[12])
            }
            state.data.analizer.filter { it[2] == chosen.id }.take(30).forEach { row ->
                Note("ANALIZER · v${row[3]} · ${row[7]} · ${row[8]}")
                if (row[9].isNotBlank()) Note(row[9])
            }
            if (results.isEmpty()) Note("Sin validaciones SCREEN para este firmware")
        }
    }
    Note("${state.pendingCount} pendientes de sincronizar")
    if (state.message.isNotEmpty()) Note(state.message)
    Action("SINCRONIZAR", enabled = state.hasKey && state.pendingCount > 0) { store.synchronize() }
    Action("ACTUALIZAR CATÁLOGO") { store.refresh() }
    Action("Exportar pruebas pendientes") { export.launch("FM1-SCREEN-validaciones.json") }
    Action("Importar pruebas pendientes") { import.launch(arrayOf("application/json", "text/plain")) }
    Disclosure("Clave de la API") {
        var secret by remember { mutableStateOf("") }
        Note(if (state.hasKey) "Clave configurada en este dispositivo" else "Clave pendiente de configurar")
        OutlinedTextField(secret, { if (it.length <= 512) secret = it }, label = { Caption("Clave privada") },
            singleLine = true, visualTransformation = PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), modifier = Modifier.fillMaxWidth())
        Action("Guardar clave", enabled = secret.isNotBlank()) {
            store.setKey(secret)
            secret = ""
        }
        Action("Eliminar clave", enabled = state.hasKey) { store.setKey(null) }
    }
}

@Composable
private fun ValidationForm(app: MainActivity, firmware: Firmware, save: (List<String>) -> Unit) {
    var version by rememberSaveable { mutableStateOf(firmware.version) }
    val metrics = remember {
        val physicallyConnected = app.connected && !app.demo
        Triple(app.mirrorStats.wire?.name.orEmpty().takeIf { physicallyConnected }.orEmpty(),
            app.link.name.takeIf { physicallyConnected }.orEmpty(),
            app.rendersPerSecond.takeIf { physicallyConnected && app.hasImage && it > 0 }?.toString().orEmpty())
    }
    var protocol by rememberSaveable { mutableStateOf(metrics.first) }
    var connection by rememberSaveable { mutableStateOf(metrics.second) }
    var fps by rememberSaveable { mutableStateOf(metrics.third) }
    var lcd by rememberSaveable { mutableStateOf(ResultStatus.PENDING) }
    var knobs by rememberSaveable { mutableStateOf(ResultStatus.PENDING) }
    var buttons by rememberSaveable { mutableStateOf(ResultStatus.PENDING) }
    var leds by rememberSaveable { mutableStateOf(ResultStatus.PENDING) }
    var notes by rememberSaveable { mutableStateOf("") }
    var physical by rememberSaveable { mutableStateOf(false) }
    TextInput("Versión exacta", version) { if (it.length <= 100) version = it }
    StatusPicker("LCD", lcd) { lcd = it }
    TextInput("Protocolo detectado", protocol) { if (it.length <= 100) protocol = it }
    TextInput("Conexión USB/BLE", connection) { if (it.length <= 50) connection = it }
    TextInput("FPS medidos", fps) { if (it.length <= 12) fps = it }
    StatusPicker("Knobs", knobs) { knobs = it }
    StatusPicker("Botones", buttons) { buttons = it }
    StatusPicker("LEDs", leds) { leds = it }
    TextInput("Observaciones", notes, singleLine = false) { if (it.length <= 4_000) notes = it }
    Toggle("Prueba realizada con el FM1 físico", physical) { physical = it }
    val fpsNumber = fps.trim().replace(',', '.')
    val validFps = fpsNumber.isEmpty() || fpsNumber.toDoubleOrNull()?.let { it.isFinite() && it >= 0 } == true
    val literalText = listOf(version, protocol, connection, notes).none { it.trimStart().startsWith('=') }
    if (!validFps) Note("Introduce un número de FPS válido")
    if (!literalText) Note("Los campos de texto no pueden empezar por =")
    Action("GUARDAR PRUEBA", enabled = version.isNotBlank() && !app.demo && validFps && literalText &&
        (physical || listOf(lcd, knobs, buttons, leds).all { it == ResultStatus.PENDING })) {
        val row = listOf(UUID.randomUUID().toString(), Instant.now().toString(), firmware.id, version.trim(),
            BuildConfig.VERSION_CODE.toString(), lcd.wireValue, protocol.trim(), connection.trim(),
            fpsNumber, knobs.wireValue, buttons.wireValue, leds.wireValue, notes)
        save(row)
    }
}

@Composable
private fun TextInput(label: String, text: String, singleLine: Boolean = true, change: (String) -> Unit) {
    OutlinedTextField(text, change, label = { Caption(label) },
        singleLine = singleLine, modifier = Modifier.fillMaxWidth().semantics { contentDescription = label })
}

@Composable
private fun StatusPicker(label: String, current: ResultStatus, change: (ResultStatus) -> Unit) {
    Disclosure("$label · ${current.label}") {
        ResultStatus.entries.forEach { result -> Action(result.label) { change(result) } }
    }
}

private fun latestFor(firmware: Firmware, rows: List<List<String>>) =
    rows.firstOrNull { it[2] == firmware.id && (firmware.version.isBlank() || it[3] == firmware.version) }

private val ResultStatus.color: Color get() = when (this) {
    ResultStatus.PASS -> Color(0xFF50C878)
    ResultStatus.PARTIAL -> Color(0xFFF4C84A)
    ResultStatus.FAIL -> Color(0xFFF47373)
    ResultStatus.PENDING -> Color(0xFFA0A6AB)
}

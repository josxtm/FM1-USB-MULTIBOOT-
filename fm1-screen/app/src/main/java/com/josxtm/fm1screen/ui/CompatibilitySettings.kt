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
import com.josxtm.fm1screen.R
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

    TextInput(screenString(R.string.compat_search), query) { query = it }
    Disclosure(screenString(R.string.compat_filter)) {
        Action(screenString(R.string.compat_all)) { filter = "" }
        ResultStatus.entries.forEach { result -> Action(result.localizedLabel()) { filter = result.wireValue } }
    }
    if (filter.isNotEmpty()) Note(screenString(R.string.compat_filter_value, ResultStatus.from(filter).localizedLabel()))
    val matching = state.data.catalog.filter { fw ->
        val text = listOf(fw.name, fw.id, fw.version, fw.family, fw.parent).joinToString(" ")
        text.contains(query.trim(), ignoreCase = true) &&
            (filter.isEmpty() || ResultStatus.from(latestFor(fw, sorted)?.get(5).orEmpty()).wireValue == filter)
    }
    val chosen = state.data.catalog.firstOrNull { it.id == selected }
    ChoiceMenu(screenString(R.string.compat_select), chosen?.name ?: screenString(R.string.compat_choose, matching.size), matching, { firmware ->
        firmware.name + firmware.version.takeIf { it.isNotBlank() }?.let { " · $it" }.orEmpty()
    }) { firmware ->
        selected = firmware.id
        history = false
        form = false
    }
    if (chosen != null) {
        Caption(chosen.name)
        Note("${screenString(R.string.batch_version)} · ${chosen.version.ifBlank { screenString(R.string.batch_no_version) }}")
        Note("${screenString(R.string.batch_family)} · ${chosen.family.ifBlank { screenString(R.string.batch_unclassified) }} · ${screenString(R.string.batch_parent)} · ${chosen.parent.ifBlank { screenString(R.string.batch_no_data) }}")
        val results = sorted.filter { it[2] == chosen.id }
        val latest = latestFor(chosen, results)
        val status = ResultStatus.from(latest?.get(5).orEmpty())
        val testedVersion = latest?.let { " · v${it[3]}" }.orEmpty()
        Note("LCD · ${status.localizedLabel()}$testedVersion", status.color)
        Note(latest?.let { screenString(R.string.compat_last_test, it[3], it[1]) } ?: screenString(R.string.compat_no_tests))
        Action(screenString(R.string.compat_validate)) { form = !form }
        if (form) androidx.compose.runtime.key(chosen.id) {
            ValidationForm(app, chosen) { row ->
                store.save(row)
                form = false
            }
        }
        Action(screenString(R.string.compat_history)) { history = !history }
        if (history) {
            results.take(50).forEach { row ->
                val pending = state.pending.any { it.id == row[0] }
                val local = if (pending) screenString(R.string.compat_pending_sync) else screenString(R.string.compat_synced)
                Note("${row[1]} · v${row[3]} · LCD ${ResultStatus.from(row[5]).localizedLabel()} · $local")
                Note("Build ${row[4]} · ${row[6]} · ${row[7]}${row[8].takeIf { it.isNotBlank() }?.let { " · $it FPS" }.orEmpty()}")
                Note("${screenString(R.string.compat_knobs)} ${ResultStatus.from(row[9]).localizedLabel()} · ${screenString(R.string.compat_buttons)} ${ResultStatus.from(row[10]).localizedLabel()} · LEDs ${ResultStatus.from(row[11]).localizedLabel()}")
                if (row[12].isNotBlank()) Note(row[12])
            }
            state.data.analizer.filter { it[2] == chosen.id }.take(30).forEach { row ->
                Note("ANALIZER · v${row[3]} · ${row[7]} · ${row[8]}")
                if (row[9].isNotBlank()) Note(row[9])
            }
            if (results.isEmpty()) Note(screenString(R.string.compat_no_screen))
        }
    }
    Note(screenString(R.string.compat_pending_count, state.pendingCount))
    if (state.message.isNotEmpty()) Note(state.message)
    Action(screenString(R.string.compat_sync), enabled = state.hasKey && state.pendingCount > 0) { store.synchronize() }
    Action(screenString(R.string.compat_refresh)) { store.refresh() }
    Action(screenString(R.string.compat_export)) { export.launch("FM1-SCREEN-validaciones.json") }
    Action(screenString(R.string.compat_import)) { import.launch(arrayOf("application/json", "text/plain")) }
    Disclosure(screenString(R.string.compat_api)) {
        var secret by remember { mutableStateOf("") }
        Note(if (state.hasKey) screenString(R.string.compat_key_ready) else screenString(R.string.compat_key_missing))
        OutlinedTextField(secret, { if (it.length <= 512) secret = it }, label = { Caption(screenString(R.string.compat_private)) },
            singleLine = true, visualTransformation = PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password), modifier = Modifier.fillMaxWidth())
        Action(screenString(R.string.compat_save_key), enabled = secret.isNotBlank()) {
            store.setKey(secret)
            secret = ""
        }
        Action(screenString(R.string.compat_delete_key), enabled = state.hasKey) { store.setKey(null) }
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
    TextInput(screenString(R.string.compat_version), version) { if (it.length <= 100) version = it }
    StatusPicker("LCD", lcd) { lcd = it }
    TextInput(screenString(R.string.compat_protocol), protocol) { if (it.length <= 100) protocol = it }
    TextInput(screenString(R.string.compat_connection), connection) { if (it.length <= 50) connection = it }
    TextInput(screenString(R.string.compat_fps), fps) { if (it.length <= 12) fps = it }
    StatusPicker(screenString(R.string.compat_knobs), knobs) { knobs = it }
    StatusPicker(screenString(R.string.compat_buttons), buttons) { buttons = it }
    StatusPicker("LEDs", leds) { leds = it }
    TextInput(screenString(R.string.compat_notes), notes, singleLine = false) { if (it.length <= 4_000) notes = it }
    Toggle(screenString(R.string.compat_physical), physical) { physical = it }
    val fpsNumber = fps.trim().replace(',', '.')
    val validFps = fpsNumber.isEmpty() || fpsNumber.toDoubleOrNull()?.let { it.isFinite() && it >= 0 } == true
    val literalText = listOf(version, protocol, connection, notes).none { it.trimStart().startsWith('=') }
    if (!validFps) Note(screenString(R.string.compat_invalid_fps))
    if (!literalText) Note(screenString(R.string.compat_invalid_text))
    Action(screenString(R.string.compat_save), enabled = version.isNotBlank() && !app.demo && validFps && literalText &&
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
    Disclosure("$label · ${current.localizedLabel()}") {
        ResultStatus.entries.forEach { result -> Action(result.localizedLabel()) { change(result) } }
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

@Composable
private fun ResultStatus.localizedLabel(): String = screenString(when (this) {
    ResultStatus.PENDING -> R.string.compat_pending
    ResultStatus.PASS -> R.string.compat_pass
    ResultStatus.PARTIAL -> R.string.compat_partial
    ResultStatus.FAIL -> R.string.compat_fail
})

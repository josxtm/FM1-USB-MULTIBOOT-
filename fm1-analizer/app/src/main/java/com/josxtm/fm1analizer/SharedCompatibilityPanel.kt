package com.josxtm.fm1analizer

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import com.josxtm.fm1compatibility.CompatibilityState
import java.time.Instant
import java.util.UUID

@Composable
internal fun SharedCompatibilityPanel(app: MainActivity) {
    val store = app.compatibility
    var state by remember { mutableStateOf(CompatibilityState()) }
    DisposableEffect(store) {
        val unsubscribe = store.observe { state = it }
        onDispose { unsubscribe() }
    }
    var secret by remember { mutableStateOf("") }
    var id by remember { mutableStateOf("") }
    var version by remember { mutableStateOf("") }
    var family by remember { mutableStateOf("") }
    var parent by remember { mutableStateOf("") }
    var protocol by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("investigating") }
    var notes by remember { mutableStateOf("") }
    val selected = state.data.catalog.firstOrNull { it.id == id }
    Section("Base compartida", "GOOGLE SHEETS") {
        Small("Pendientes: ${state.pendingCount} · Clave: ${if (state.hasKey) "configurada" else "sin configurar"}")
        Small(state.message)
        OutlinedTextField(secret, { secret = it }, label = { Text("Clave API") },
            visualTransformation = PasswordVisualTransformation(), singleLine = true, modifier = Modifier.fillMaxWidth())
        TinyButton("Guardar clave", secret.isNotBlank()) { store.setKey(secret.trim()); secret = "" }
        TinyButton("Eliminar clave", state.hasKey) { store.setKey(null) }
        TinyButton("Actualizar catálogo") { store.refresh() }
        TinyButton("Sincronizar", state.hasKey) { store.synchronize() }
    }
    Section("Registrar hallazgo", "ANALIZER") {
        Options(selected?.name ?: "Seleccionar firmware", state.data.catalog, { it.name }) {
            id = it.id; version = it.version; family = it.family; parent = it.parent
        }
        OutlinedTextField(version, { version = it }, label = { Text("Versión exacta") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(family, { family = it }, label = { Text("Familia") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(parent, { parent = it }, label = { Text("Firmware padre") }, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(protocol, { protocol = it }, label = { Text("Protocolo observado") }, modifier = Modifier.fillMaxWidth())
        Options(status, listOf("pending", "investigating", "verified", "inconclusive"), { it }) { status = it }
        OutlinedTextField(notes, { notes = it }, label = { Text("Hallazgos y evidencia") }, modifier = Modifier.fillMaxWidth())
        TinyButton("Guardar hallazgo", selected != null && version.isNotBlank() && notes.isNotBlank() && notes.length <= 4000) {
            store.save(listOf(UUID.randomUUID().toString(), Instant.now().toString(), id, version.trim(),
                BuildConfig.VERSION_CODE.toString(), family, parent, protocol, status, notes))
        }
    }
    Section("Resultados físicos SCREEN") {
        val rows = state.data.screen.filter { it[2] == id }.takeLast(50).reversed()
        if (rows.isEmpty()) Small("Sin resultados publicados para este firmware.")
        rows.forEach { row -> Small("${row[3]} · LCD ${row[5]} · ${row[6]} · ${row[12]}") }
    }
    Section("Hallazgos publicados") {
        state.data.analizer.filter { it[2] == id }.takeLast(30).reversed().forEach { row ->
            Small("${row[3]} · ${row[8]} · ${row[9]}")
        }
    }
}

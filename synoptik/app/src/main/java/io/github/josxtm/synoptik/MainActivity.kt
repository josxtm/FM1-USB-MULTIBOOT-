package io.github.josxtm.synoptik

import android.net.Uri
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.sizeIn
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.LifecycleStartEffect
import androidx.lifecycle.repeatOnLifecycle
import android.content.Intent
import android.graphics.Bitmap
import android.os.SystemClock
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.withContext

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val preferences = getSharedPreferences("source", MODE_PRIVATE)
        val store = RegionStore(applicationContext)
        setContent {
            MaterialTheme(colorScheme = darkColorScheme(
                primary = Color(0xff83e5bb),
                background = Color(0xff0b1115),
                surface = Color(0xff141d23),
                onSurface = Color(0xffeef7f3),
                error = Color(0xffff9999),
            )) {
                Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
                    var video by rememberSaveable { mutableStateOf(preferences.getString("video", null)) }
                    var usb by rememberSaveable { mutableStateOf<String?>(null) }
                    var locked by rememberSaveable { mutableStateOf(false) }
                    var confirmUnlock by rememberSaveable { mutableStateOf(false) }
                    var diagnostic by rememberSaveable { mutableStateOf(false) }
                    var importError by remember { mutableStateOf<String?>(null) }
                    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
                        if (uri != null && uri.scheme == "content") {
                            val granted = runCatching {
                                contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION)
                            }.isSuccess
                            if (granted) {
                                val previous = preferences.getString("localDocument", null)
                                preferences.edit().putString("video", uri.toString())
                                    .putString("localDocument", uri.toString()).apply()
                                usb = null
                                video = uri.toString()
                                importError = null
                                if (previous != null && previous != video) {
                                    runCatching { contentResolver.releasePersistableUriPermission(
                                        Uri.parse(previous), Intent.FLAG_GRANT_READ_URI_PERMISSION,
                                    ) }
                                }
                            } else {
                                importError = "El proveedor no permite conservar el acceso. Elige un vídeo del dispositivo."
                            }
                        }
                    }
                    LaunchedEffect(locked, diagnostic) {
                        val bars = WindowCompat.getInsetsController(window, window.decorView)
                        if (locked && !diagnostic) {
                            bars.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                            bars.hide(WindowInsetsCompat.Type.systemBars())
                            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                        } else {
                            bars.show(WindowInsetsCompat.Type.systemBars())
                            window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                        }
                    }
                    BackHandler(diagnostic || locked) {
                        if (diagnostic) diagnostic = false else confirmUnlock = true
                    }
                    if (confirmUnlock) {
                        AlertDialog(
                            onDismissRequest = { confirmUnlock = false },
                            title = { Text("¿Salir del modo bloqueado?") },
                            confirmButton = {
                                TextButton(onClick = {
                                    locked = false
                                    confirmUnlock = false
                                }) { Text("Salir del bloqueo") }
                            },
                            dismissButton = {
                                TextButton(onClick = { confirmUnlock = false }) { Text("Cancelar") }
                            },
                        )
                    }
                    Box(Modifier.fillMaxSize()) {
                        Column(if (locked) Modifier.fillMaxSize() else Modifier.windowInsetsPadding(WindowInsets.safeDrawing).padding(8.dp)) {
                            if (!locked) FlowRow(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalArrangement = Arrangement.spacedBy(0.dp)) {
                                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    Image(painterResource(R.drawable.synoptik_icon), null, Modifier.size(24.dp))
                                    Text("SYNOPTIK !!", style = MaterialTheme.typography.titleMedium)
                                }
                                if (diagnostic) {
                                    OutlinedButton(onClick = { diagnostic = false }) { Text("Volver al Studio") }
                                } else {
                                    OutlinedButton(onClick = { picker.launch(arrayOf("video/*")) }) { Text("Vídeo") }
                                    OutlinedButton(onClick = {
                                        usb = null
                                        video = null
                                        importError = null
                                        preferences.edit().remove("video").apply()
                                    }, enabled = video != null || usb != null) { Text("Demo") }
                                    OutlinedButton(onClick = { diagnostic = true }) { Text("USB") }
                                    Button(onClick = { locked = true }) { Text("Bloquear Studio") }
                                }
                            }
                            if (!locked) importError?.let { Text(it, color = MaterialTheme.colorScheme.error) }
                            if (diagnostic) {
                                UsbDiagnostics { model ->
                                    usb = model
                                    diagnostic = false
                                    importError = null
                                }
                            } else key(usb, video) {
                                Studio(usb ?: video, locked, store, usb != null)
                            }
                        }
                        if (locked) {
                            Button(onClick = { confirmUnlock = true }, modifier = Modifier.align(Alignment.TopEnd)
                                .sizeIn(minWidth = 48.dp, minHeight = 48.dp)) { Text("Salir") }
                        }
                    }
                }
            }
        }
    }
}

@Composable
internal fun Studio(
    source: String?, locked: Boolean, store: RegionStore, usb: Boolean,
    stream: suspend (android.content.Context, String, UsbPublication, suspend (String, UsbImage?) -> Unit) -> Unit = ::captureUsb,
    createOptics: ((String, java.io.File) -> OpticalSession)? = opticalFactory,
    startAutomatic: Boolean = false,
) {
    val context = LocalContext.current.applicationContext
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var regions by rememberSaveable(stateSaver = RegionStore.saver(source)) { mutableStateOf(store.load(source)) }
    var selected by rememberSaveable { mutableStateOf(0) }
    var position by rememberSaveable { mutableLongStateOf(0L) }
    var playing by rememberSaveable { mutableStateOf(false) }
    var seekTo by remember { mutableStateOf<Long?>(null) }
    var duration by remember { mutableLongStateOf(0L) }
    var frame by remember { mutableStateOf<Bitmap?>(null) }
    var error by remember { mutableStateOf<String?>(null) }
    var message by remember { mutableStateOf("") }

    var desktop by rememberSaveable { mutableStateOf(false) }
    var automatic by rememberSaveable { mutableStateOf(startAutomatic) }
    var opticalError by remember { mutableStateOf<String?>(null) }
    var action by remember { mutableStateOf<OpticalAction?>(null) }
    var optical by remember { mutableStateOf(OpticalOutput()) }
    fun request(next: OpticalAction?) {
        opticalError = null
        automatic = next != null
        action = next
        optical = OpticalOutput()
    }
    var panels by remember { mutableStateOf<List<Rectified>?>(if (usb) emptyList() else null) }
    var status by remember { mutableStateOf("Conectando") }
    var received by remember { mutableLongStateOf(0) }

    var cameraControls by remember { mutableStateOf(CameraControls()) }
    var currentGate by remember { mutableStateOf<UsbPublication?>(null) }
    fun clearUsb(reason: String) {
        frame = null
        panels = emptyList()
        optical = OpticalOutput()
        action = null
        status = reason
        cameraControls = CameraControls()
    }
    if (usb) LifecycleStartEffect(source) {
        onStopOrDispose {
            currentGate?.close()
            clearUsb("Conectando")
        }
    }

    LaunchedEffect(source, lifecycle) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            if (usb) {
                var opticalGeneration: Long? = null
                val capture = createOptics?.invoke(requireNotNull(source), context.noBackupFilesDir)
                lateinit var gate: UsbPublication
                gate = UsbPublication { id ->
                    launch(Dispatchers.Main.immediate) {
                        gate.clearIfLost(id) { clearUsb("Desconectada") }
                    }
                }
                gate.preferDetail = context.getSharedPreferences("source", 0).getBoolean("detail4k", true)
                currentGate = gate
                val watchdog = launch {
                    while (true) {
                        val now = SystemClock.elapsedRealtime()
                        cameraControls = gate.controls
                        panels = panels?.expire(now)
                        if (frame != null && !freshUsbFrame(now, received)) {
                            frame = null
                            panels = emptyList()
                            optical = OpticalOutput()
                            status = "Imagen caducada"
                        }
                        delay(25)
                    }
                }
                try {
                    stream(context, requireNotNull(source), gate) frameCallback@{ state, incoming ->
                        if (incoming == null) {
                            capture?.close()
                            clearUsb(state)
                            return@frameCallback
                        }
                        // An old callback must not mutate native tracking even if its UI write is rejected.
                        if (!gate.accepts(incoming.stamp)) return@frameCallback
                        if (opticalGeneration != incoming.stamp.generation) {
                            if (opticalGeneration != null) {
                                capture?.close()
                                clearUsb("Nueva sesión USB")
                            }
                            opticalGeneration = incoming.stamp.generation
                        }
                        val snapshot = regions
                        val auto = automatic
                        val pending = action
                        var result = OpticalOutput()
                        var failed = false
                        val outputs = withContext(Dispatchers.Default) {
                            if (auto && opticalError != null) {
                                emptyList()
                            } else if (!auto) {
                                capture?.close()
                                snapshot.map { Rectified(it, rectify(incoming.image, it), received = incoming.received) }
                            } else {
                                try {
                                    result = checkNotNull(capture).process(incoming, snapshot, pending)
                                    result.panels
                                } catch (failure: Throwable) {
                                    if (failure is CancellationException ||
                                        (failure !is Exception && failure !is LinkageError)) throw failure
                                    capture?.close()
                                    failed = true
                                    result = OpticalOutput(label = "Calibración no disponible. Revisa esquinas y carcasa.")
                                    emptyList()
                                }
                            }
                        }
                        if (auto == automatic && pending === action) {
                            val now = SystemClock.elapsedRealtime()
                            gate.publish(incoming.stamp, incoming.received, now) {
                                action = null
                                if (failed) opticalError = result.label + " Elige Manual o vuelve a calibrar."
                                received = incoming.received
                                optical = result.copy(panels = emptyList())
                                panels = outputs.expire(now)
                                frame = incoming.image
                                status = state
                            }
                        }
                    }
                } catch (cancelled: CancellationException) {
                    throw cancelled
                } catch (_: Exception) {
                    status = "Error de captura. Vuelve a seleccionar USB."
                } catch (_: LinkageError) {
                    status = "Biblioteca UVC incompatible con este dispositivo."
                } finally {
                    gate.close()
                    watchdog.cancel()
                    capture?.close()
                    optical = OpticalOutput()
                    panels = emptyList()
                    frame = null
                }
                return@repeatOnLifecycle
            }
            var decoder: ReplaySource? = null
            val uri = source?.let(Uri::parse)
            try {
                withContext(Dispatchers.IO) { decoder = ReplaySource(context, uri) }
                val replay = requireNotNull(decoder)
                duration = replay.durationMs
                error = null
                snapshotFlow { Pair(playing, seekTo) }.collectLatest { (running, seek) ->
                    val start = (seek ?: position).coerceIn(0, duration - 1)
                    val epoch = SystemClock.elapsedRealtime()
                    do {
                        val before = SystemClock.elapsedRealtime()
                        val at = (start + (before - epoch)).coerceAtMost(duration - 1)
                        val decoded = withContext(Dispatchers.IO) { replay.frame(at) }
                        frame = decoded
                        position = at
                        error = if (decoded == null) "No se pudo leer este fotograma." else null
                        if (!running || decoded == null || at >= duration - 1) {
                            if (running) playing = false
                            break
                        }
                        delay((200 - (SystemClock.elapsedRealtime() - before)).coerceAtLeast(1))
                    } while (true)
                }
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                frame = null
                duration = 0
                playing = false
                error = "No se puede reproducir este archivo. Comprueba el acceso y el formato de vídeo."
            } finally {
                withContext(kotlinx.coroutines.NonCancellable + Dispatchers.IO) { decoder?.close() }
            }
        }
    }

    if (locked) {
        Box(Modifier.fillMaxSize()) {
            PanelPreviews(frame, regions, false, Modifier.fillMaxSize(), panels, source ?: "demo", true)
            val label = when {
                !usb -> "REPLAY"
                frame == null -> "USB · $status"
                panels.orEmpty().none { it.image != null } -> opticalError ?: optical.label.ifBlank { "Sin señal" }
                automatic -> "LIVE · ${optical.label}"
                else -> "LIVE · Manual"
            }
            Text(label, Modifier.align(Alignment.BottomStart), color = MaterialTheme.colorScheme.primary)
        }
        return
    }
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(
            when {
                usb && automatic -> "USB · ${opticalError ?: optical.label} · $status"
                usb && frame != null -> "USB · Manual · $status"
                usb -> "USB · $status"
                source == null -> "DEMO · REPLAY"
                else -> "VÍDEO LOCAL · REPLAY"
            },
            color = MaterialTheme.colorScheme.primary,
            style = MaterialTheme.typography.labelLarge,
        )
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        if (usb && automatic && !locked) {
            OutlinedButton(onClick = {
                panels = emptyList()
                request(null)
            }) { Text("Volver a manual") }
        }
        if (!locked) FilterChip(desktop, onClick = { desktop = !desktop },
            label = { Text(if (desktop) "Volver al editor" else "Escritorio libre") })
        BoxWithConstraints(Modifier.fillMaxWidth().weight(1f)) {
            val wide = maxWidth >= 600.dp
            val editRegion = regions[selected]
            val panelEditor: @Composable (Modifier) -> Unit = { modifier ->
                Column(modifier, verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    if (!usb) ReplayControls(playing, position, duration, onPlay = {
                        seekTo = if (!playing && position >= duration - 1) 0L else null
                        playing = !playing
                    }, onSeek = {
                        playing = false
                        seekTo = it
                    })
                    frame?.let { current ->
                        if (usb) CameraSettings(cameraControls) { currentGate?.cameraCommand?.set(it) }
                        var showOptics by remember { mutableStateOf(false) }
                        if (usb && opticalFactory != null) {
                            FilterChip(showOptics, onClick = { showOptics = !showOptics }, label = { Text("Calibración automática") })
                        }
                        if (usb && opticalFactory != null && (showOptics || optical.choices.isNotEmpty())) {
                            Text("Ajusta el LCD en posición de lectura con la carcasa visible. Calibra sin espejo. Confirma los centros (x, y) desde arriba a la izquierda.")
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                fun switch(next: OpticalAction?) {
                                    panels = emptyList()
                                    request(next)
                                }
                                Button(onClick = { switch(OpticalAction.Learn(current, editRegion)) },
                                    enabled = !editRegion.mirrorX && !editRegion.mirrorY &&
                                        editRegion.isValid(current.width, current.height)) { Text("Calibrar ${editRegion.id}") }
                                Button(onClick = { switch(OpticalAction.Scan) }) { Text("Escanear referencia") }
                                val choices = optical.choices
                                choices.forEach { first ->
                                    regions.forEach { region ->
                                        OutlinedButton(onClick = {
                                            switch(OpticalAction.Assign(mapOf(region.id to first)))
                                        }) { Text("${region.id} ${first.positionLabel()}") }
                                    }
                                    choices.filter { it != first }.forEach { second ->
                                        Button(onClick = {
                                            switch(OpticalAction.Assign(mapOf("A" to first, "B" to second)))
                                        }) { Text("A ${first.positionLabel()} · B ${second.positionLabel()}") }
                                    }
                                }
                            }
                        }
                        RegionEditor(current, regions, selected, onSelect = { selected = it }, onEdit = { replacement ->
                            regions = regions.toMutableList().apply { set(selected, replacement) }
                            message = ""
                        })
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Button(
                                onClick = {
                                    val snapshot = regions
                                    val saved = store.save(source, snapshot)
                                    message = if (saved) "Recortes guardados" else "No se pudieron guardar los recortes"
                                },
                                enabled = regions.all { it.isValid(current.width, current.height) },
                            ) { Text("Guardar recortes") }
                            OutlinedButton(onClick = {
                                regions = regions.toMutableList().apply { set(selected, defaultRegions(source == null)[selected]) }
                                message = ""
                            }) { Text("Restablecer ${editRegion.id}") }
                        }
                    }
                    if (message.isNotEmpty()) Text(message)
                }
            }
            if (desktop) {
                PanelPreviews(frame, regions, wide, Modifier.fillMaxSize(), panels, source ?: "demo", locked)
            } else if (wide) {
                Row(Modifier.fillMaxSize(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    panelEditor(Modifier.weight(1.25f).verticalScroll(rememberScrollState()))
                    PanelPreviews(frame, regions, false, Modifier.weight(1f).fillMaxSize(), panels, source ?: "demo", true)
                }
            } else {
                Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    panelEditor(Modifier.fillMaxWidth())
                    PanelPreviews(frame, regions, false, Modifier.fillMaxWidth(), panels)
                }
            }
        }
    }
}

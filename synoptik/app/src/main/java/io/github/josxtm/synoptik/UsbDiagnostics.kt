package io.github.josxtm.synoptik

import android.Manifest
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.hardware.usb.UsbConstants
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import java.util.Locale
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

@Composable
internal fun UsbDiagnostics(onStart: (String) -> Unit) {
    val context = LocalContext.current
    val manager = context.getSystemService(UsbManager::class.java)
    val action = "${context.packageName}.USB_PERMISSION"
    var requested by remember { mutableStateOf<UsbDevice?>(null) }
    var selected by remember { mutableStateOf<UsbDevice?>(null) }
    var devices by remember { mutableStateOf<List<UsbDevice>>(emptyList()) }
    var message by remember { mutableStateOf<String?>(null) }
    val preferences = context.getSharedPreferences("source", 0)
    var detail by remember { mutableStateOf(preferences.getBoolean("detail4k", true)) }
    var modes by remember { mutableStateOf<List<UvcMode>>(emptyList()) }

    fun requestUsb(device: UsbDevice) {
        if (manager.hasPermission(device)) {
            selected = device
            requested = null
        } else {
            val result = PendingIntent.getBroadcast(
                context, device.deviceId, Intent(action).setPackage(context.packageName),
                PendingIntent.FLAG_MUTABLE or PendingIntent.FLAG_ONE_SHOT,
            )
            if (runCatching { manager.requestPermission(device, result) }.isFailure) {
                requested = null
                message = "No se pudo solicitar acceso USB."
            }
        }
    }

    val requestCamera = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { allowed ->
        if (allowed) requested?.let(::requestUsb) else {
            message = "Android pide permiso de cámara para autorizar el dispositivo USB."
            requested = null
        }
    }

    DisposableEffect(manager, action) {
        val receiver = object : BroadcastReceiver() {
            override fun onReceive(context: Context, intent: Intent) {
                if (intent.action != action) return
                val device = requested ?: return
                if (manager.hasPermission(device)) selected = device
                else message = "Acceso USB denegado o dispositivo desconectado."
                requested = null
            }
        }
        ContextCompat.registerReceiver(context, receiver, IntentFilter(action), ContextCompat.RECEIVER_NOT_EXPORTED)
        onDispose { context.unregisterReceiver(receiver) }
    }

    LaunchedEffect(manager) {
        while (true) {
            devices = manager.deviceList.values.filter { device ->
                (0 until device.interfaceCount).any {
                    device.getInterface(it).interfaceClass == UsbConstants.USB_CLASS_VIDEO
                }
            }.sortedBy { it.deviceId }
            if (selected != null && selected !in devices) {
                selected = null
                modes = emptyList()
                message = "Cámara desconectada."
            }
            delay(600)
        }
    }
    LaunchedEffect(selected) {
        val device = selected ?: return@LaunchedEffect
        val advertised = withContext(Dispatchers.IO) { runCatching { readModes(manager, device) }.getOrNull() }
        modes = advertised.orEmpty()
        message = when {
            advertised == null -> "No se pudieron leer los descriptores de la cámara."
            advertised.isEmpty() -> "No se encontraron modos MJPEG o sin comprimir en los descriptores."
            else -> null
        }
    }

    Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(top = 12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Diagnóstico USB", style = MaterialTheme.typography.titleLarge)
        if (devices.isEmpty()) Text("Conecta una cámara UVC por USB.")
        devices.forEach { device ->
            OutlinedButton(enabled = requested == null, onClick = {
                message = null
                selected = null
                modes = emptyList()
                requested = device
                if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                    requestUsb(device)
                } else {
                    requestCamera.launch(Manifest.permission.CAMERA)
                }
            }) {
                Text(String.format(Locale.ROOT, "%s · %04X:%04X", device.productName ?: "Cámara UVC", device.vendorId, device.productId))
            }
        }
        message?.let { Text(it) }
        selected?.let { device ->
            androidx.compose.foundation.layout.Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                androidx.compose.material3.FilterChip(detail, onClick = { detail = true }, label = { Text("Detalle 4K") })
                androidx.compose.material3.FilterChip(!detail, onClick = { detail = false }, label = { Text("Full HD") })
            }
            OutlinedButton(onClick = { preferences.edit().putBoolean("detail4k", detail).apply(); onStart(device.usbKey()) }, enabled = requested == null) {
                Text("Iniciar captura USB")
            }
            Text("Modos anunciados · captura sin negociar", color = MaterialTheme.colorScheme.primary)
            modes.forEach { mode ->
                val values = (if (mode.continuous) mode.intervals100ns.take(2).reversed() else mode.intervals100ns)
                    .joinToString(if (mode.continuous) "–" else ", ") { String.format(Locale.ROOT, "%.2f", 10_000_000.0 / it) }
                Text("${mode.format} · ${mode.width} × ${mode.height} · $values fps")
            }
        }
    }
}

/** Standard USB GET_DESCRIPTOR only. Does not claim an interface, start a stream, or set controls. */
private fun readModes(manager: UsbManager, device: UsbDevice): List<UvcMode>? {
    val connection = manager.openDevice(device) ?: return null
    try {
        var readConfiguration = false
        val modes = buildList {
            repeat(device.configurationCount) { index ->
                val header = ByteArray(9)
                val configurationDescriptor = (2 shl 8) or index
                if (connection.controlTransfer(0x80, 6, configurationDescriptor, 0, header, header.size, 600) == header.size) {
                    val size = (header[2].toInt() and 0xff) or ((header[3].toInt() and 0xff) shl 8)
                    if (size >= header.size) {
                        val bytes = ByteArray(size)
                        val read = connection.controlTransfer(0x80, 6, configurationDescriptor, 0, bytes, size, 1200)
                        if (read >= header.size) {
                            readConfiguration = true
                            addAll(parseUvcModes(bytes.copyOf(read)))
                        }
                    }
                }
            }
        }
        return modes.distinct().takeIf { readConfiguration }
    } finally {
        connection.close()
    }
}

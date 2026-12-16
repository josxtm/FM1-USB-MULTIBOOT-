// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import android.Manifest
import android.annotation.SuppressLint
import android.app.PendingIntent
import android.bluetooth.*
import android.bluetooth.le.*
import android.content.*
import android.content.pm.PackageManager
import android.hardware.usb.*
import android.media.midi.*
import android.os.*
import androidx.core.content.ContextCompat
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID

internal data class MidiPort(val device: MidiDeviceInfo, val number: Int, val title: String, val inputCount: Int) {
    val id = "${device.id}:$number"
}
internal data class UsbRow(val name: String, val id: Int, val permission: Boolean, val document: JSONObject)
internal data class BleRow(val key: Int, val title: String, val rssi: Int, val uuids: List<String>)
internal data class TransportState(val midi: List<MidiPort> = emptyList(), val usb: List<UsbRow> = emptyList(),
                                   val ble: List<BleRow> = emptyList(), val scanning: Boolean = false,
                                   val link: String? = null, val detail: String = "RX ONLY", val bleServices: String? = null)

@SuppressLint("MissingPermission")
@Suppress("DEPRECATION")
internal class Transport(context: Context, private val engine: CaptureEngine) {
    private val app = context.applicationContext
    private val usb = app.getSystemService(UsbManager::class.java)
    private val midi = app.getSystemService(MidiManager::class.java)
    private val bluetooth = app.getSystemService(BluetoothManager::class.java)
    private val handler = Handler(Looper.getMainLooper())
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val updates = MutableStateFlow(TransportState())
    val state = updates.asStateFlow()
    private var generation = 0L
    private var deviceId: Int? = null
    private var active: OpenMidi? = null
    private var pending: Job? = null
    private var scanner: BluetoothLeScanner? = null
    private var scan: ScanCallback? = null
    private var gatt: BluetoothGatt? = null
    private val blePeers = linkedMapOf<Int, Pair<BluetoothDevice,BleRow>>()
    private var closed = false
    private val permissionAction = "${app.packageName}.USB_PERMISSION"
    private val midiService = UUID.fromString("03b80e5a-ede8-4b33-a751-6ce34ec4c700")
    private val midiCharacteristic = UUID.fromString("7772e5db-3868-4112-a1a9-f2669d106bf3")

    private val usbEvents = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) { refresh() }
    }
    private val deviceEvents = object : MidiManager.DeviceCallback() {
        override fun onDeviceAdded(info: MidiDeviceInfo) = refresh()
        override fun onDeviceRemoved(info: MidiDeviceInfo) {
            if (deviceId == info.id) disconnect("Android retiró el puerto MIDI")
            refresh()
        }
    }

    init {
        ContextCompat.registerReceiver(app, usbEvents, IntentFilter().apply {
            addAction(permissionAction)
            addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED)
            addAction(UsbManager.ACTION_USB_DEVICE_DETACHED)
        }, ContextCompat.RECEIVER_NOT_EXPORTED)
        if (Build.VERSION.SDK_INT >= 33) midi?.registerDeviceCallback(MidiManager.TRANSPORT_MIDI_BYTE_STREAM,
            app.mainExecutor, deviceEvents)
        else midi?.registerDeviceCallback(deviceEvents, handler)
        refresh()
    }

    fun permissions(): Array<String> = if (Build.VERSION.SDK_INT >= 31)
        arrayOf(Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT)
        else arrayOf(Manifest.permission.ACCESS_FINE_LOCATION)
    fun hasBlePermissions() = permissions().all { ContextCompat.checkSelfPermission(app, it) == PackageManager.PERMISSION_GRANTED }

    fun refresh(detail: String? = null) {
        if (closed) return
        val input = if (Build.VERSION.SDK_INT >= 33) midi?.getDevicesForTransport(MidiManager.TRANSPORT_MIDI_BYTE_STREAM)?.toList()
            else midi?.devices?.toList()
        val ports = input.orEmpty().filter { it.type in setOf(MidiDeviceInfo.TYPE_USB, MidiDeviceInfo.TYPE_BLUETOOTH) }
            .flatMap { info ->
                val label = info.properties.getString(MidiDeviceInfo.PROPERTY_NAME) ?: "Dispositivo MIDI"
                info.ports.filter { it.type == MidiDeviceInfo.PortInfo.TYPE_OUTPUT }.map {
                    MidiPort(info, it.portNumber, "$label · OUT ${it.portNumber} ${it.name}".trim(), info.inputPortCount)
                }
            }.sortedBy { it.title }
        val nodes = usb?.deviceList?.values.orEmpty().map { node ->
            UsbRow(node.productName ?: node.deviceName, node.deviceId,
                usb?.hasPermission(node) == true, usbInfo(node, false))
        }.sortedBy { it.id }
        updates.value = updates.value.copy(midi = ports, usb = nodes, detail = detail ?: updates.value.detail)
    }

    fun requestUsb(id: Int) {
        val node = usb?.deviceList?.values?.firstOrNull { it.deviceId == id } ?: return
        if (usb.hasPermission(node)) { inspectUsb(id); return }
        // Mutable is required for USB extras. Explicit package and a private receiver keep it app-local.
        val intent = Intent(permissionAction).setPackage(app.packageName)
        val token = PendingIntent.getBroadcast(app, node.deviceId, intent, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_MUTABLE)
        runCatching { usb.requestPermission(node, token) }.onFailure { refresh(it.localizedMessage) }
    }

    fun inspectUsb(id: Int) {
        val node = usb?.deviceList?.values?.firstOrNull { it.deviceId == id } ?: return
        scope.launch {
            val json = withContext(Dispatchers.IO) { usbInfo(node, true) }
            updates.value = updates.value.copy(usb = updates.value.usb.map { if (it.id == id) it.copy(document = json) else it })
        }
    }

    private fun usbInfo(dev: UsbDevice, readRaw: Boolean): JSONObject {
        val may = usb?.hasPermission(dev) == true
        val configurations = JSONArray()
        for (c in 0 until dev.configurationCount) {
            val config = dev.getConfiguration(c)
            val interfaces = JSONArray()
            for (i in 0 until config.interfaceCount) {
                val intf = config.getInterface(i)
                val endpoints = JSONArray()
                for (e in 0 until intf.endpointCount) {
                    val endpoint = intf.getEndpoint(e)
                    endpoints.put(JSONObject().put("address", endpoint.address)
                        .put("direction", if (endpoint.direction == UsbConstants.USB_DIR_IN) "IN" else "OUT")
                        .put("type", endpoint.type).put("maxPacket", endpoint.maxPacketSize).put("interval", endpoint.interval))
                }
                interfaces.put(JSONObject().put("id", intf.id).put("alternate", intf.alternateSetting)
                    .put("class", intf.interfaceClass).put("subclass", intf.interfaceSubclass)
                    .put("protocol", intf.interfaceProtocol).put("endpoints", endpoints))
            }
            configurations.put(JSONObject().put("id", config.id).put("name", config.name ?: "")
                .put("maxPowerMa", config.maxPower).put("interfaces", interfaces))
        }
        val document = JSONObject().put("vid", "%04X".format(dev.vendorId)).put("pid", "%04X".format(dev.productId))
            .put("manufacturer", dev.manufacturerName ?: "").put("product", dev.productName ?: "")
            .put("class", dev.deviceClass).put("subclass", dev.deviceSubclass).put("protocol", dev.deviceProtocol)
            .put("version", dev.version ?: "").put("permission", may).put("configurations", configurations)
        if (readRaw && may) {
            runCatching {
                val link = usb?.openDevice(dev) ?: return@runCatching
                try {
                    link.rawDescriptors?.let { document.put("rawDescriptorsHex", it.hex()) }
                } finally {
                    link.close()
                }
            }
        }
        return document
    }

    fun localSerial(id: Int): String? {
        val node = usb?.deviceList?.values?.firstOrNull { it.deviceId == id } ?: return null
        return if (usb.hasPermission(node)) runCatching { node.serialNumber }.getOrNull() else null
    }

    fun connect(port: MidiPort, declared: String) {
        disconnect("Abriendo ${port.title}")
        val expected = generation
        val dev = port.device
        val usbNode = if (Build.VERSION.SDK_INT >= 33)
            dev.properties.getParcelable(MidiDeviceInfo.PROPERTY_USB_DEVICE, UsbDevice::class.java)
        else dev.properties.getParcelable(MidiDeviceInfo.PROPERTY_USB_DEVICE) as? UsbDevice
        val isUsb = dev.type == MidiDeviceInfo.TYPE_USB
        val candidate = usbNode?.let { UsbEvidence(it.vendorId, it.productId, it.productName.orEmpty(), it.manufacturerName.orEmpty()) }
        val transport = if (isUsb) "USB MIDI" else "BLE MIDI"
        deviceId = dev.id
        val ready = midi ?: run { refresh("Android MIDI no disponible"); return }
        try {
            ready.openDevice(dev, { opened ->
                if (opened == null) refresh("Android no abrió el dispositivo MIDI")
                else adopt(opened, port.number, declared, port.title, transport, candidate, usbNode,
                    expected, if (isUsb) null else updates.value.bleServices)
            }, handler)
        } catch (ex: Exception) {
            refresh(ex.localizedMessage)
        }
    }

    fun connectBle(key: Int, declared: String) {
        if (!hasBlePermissions()) { refresh("Concede permisos de Bluetooth"); return }
        val peer = blePeers[key] ?: return
        if (gatt != null) { refresh("Espera a que termine la inspección BLE"); return }
        stopScan()
        disconnect("Abriendo BLE MIDI")
        val expected = generation
        try {
            midi?.openBluetoothDevice(peer.first, { opened ->
                if (opened == null) refresh("Android no abrió BLE MIDI. Comprueba Bluetooth y los permisos.")
                else {
                    val port = opened.info.ports.firstOrNull { it.type == MidiDeviceInfo.PortInfo.TYPE_OUTPUT }
                    if (port == null) { opened.close(); refresh("Este dispositivo no tiene OUT MIDI") }
                    else {
                        deviceId = opened.info.id
                        val document = bleJson(peer.second, null).toString(2)
                        adopt(opened, port.portNumber, declared, peer.second.title, "BLE MIDI",
                            null, null, expected, document)
                    }
                }
            }, handler)
        } catch (ex: Exception) { refresh(ex.localizedMessage) }
    }

    private fun adopt(opened: MidiDevice, port: Int, declared: String, label: String, mode: String,
                      candidate: UsbEvidence?, usbNode: UsbDevice?, expected: Long, bleData: String?) {
        if (expected != generation || closed) { opened.close(); return }
        val output = runCatching { opened.openOutputPort(port) }.getOrNull()
        if (output == null) {
            opened.close()
            refresh("Puerto OUT ocupado o no disponible. Cierra FM1 SCREEN u otro visor.")
            return
        }
        val link = OpenMidi(opened, output)
        active = link
        pending = scope.launch {
            try {
                val usbData = usbNode?.let { withContext(Dispatchers.IO) { usbInfo(it, true).toString(2) } }
                val source = Source(mode, label, port, candidate, usbData, bleData)
                if (!engine.begin(expected, declared, source, link::write)) {
                    if (generation == expected) disconnect("No se pudo abrir la sesión local")
                    return@launch
                }
                if (expected != generation || closed) { link.close(); engine.stop("Puerto reemplazado", expected); return@launch }
                output.connect(object : MidiReceiver() {
                    override fun onSend(msg: ByteArray, offset: Int, count: Int, timestamp: Long) {
                        engine.receive(expected, msg, offset, count)
                    }
                })
                updates.value = updates.value.copy(link = mode, detail = "OUT $port abierto · ${opened.info.inputPortCount} IN del instrumento")
            } catch (_: CancellationException) {
                engine.stop("Apertura cancelada", expected)
                link.close()
            } catch (ex: Exception) {
                if (generation == expected) disconnect(ex.localizedMessage ?: "Error MIDI")
            }
        }
    }

    fun disconnect(reason: String = "Puerto cerrado") {
        val prior = generation++
        active?.close()
        active = null
        pending?.cancel()
        pending = null
        deviceId = null
        engine.stop(reason, prior)
        updates.value = updates.value.copy(link = null, detail = reason)
    }

    fun scanBle() {
        if (!hasBlePermissions()) { refresh("Concede permisos de Bluetooth"); return }
        val available = runCatching { bluetooth?.adapter?.bluetoothLeScanner }.getOrNull()
            ?: run { refresh("Activa Bluetooth para buscar BLE MIDI"); return }
        stopScan()
        blePeers.clear()
        val callback = object : ScanCallback() {
            override fun onScanResult(callbackType: Int, result: ScanResult) {
                handler.post {
                    if (scan !== this || closed) return@post
                    val dev = result.device
                    val matches = blePeers.entries.firstOrNull { it.value.first == dev }?.key
                    if (matches == null && blePeers.size >= 40) return@post
                    val key = matches ?: (blePeers.size + 1)
                    val name = result.scanRecord?.deviceName ?: runCatching { dev.name }.getOrNull() ?: "BLE MIDI $key"
                    val uuids = result.scanRecord?.serviceUuids.orEmpty().map { it.uuid.toString() }
                    blePeers[key] = dev to BleRow(key, name.take(100), result.rssi, uuids)
                    updates.value = updates.value.copy(ble = blePeers.values.map { it.second }.sortedByDescending(BleRow::rssi))
                }
            }
            override fun onScanFailed(errorCode: Int) { handler.post { stopScan(); refresh("Escaneo BLE · error $errorCode") } }
        }
        scanner = available
        scan = callback
        updates.value = updates.value.copy(scanning = true, ble = emptyList())
        runCatching {
            available.startScan(listOf(ScanFilter.Builder().setServiceUuid(ParcelUuid(midiService)).build()),
                ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_BALANCED).build(), callback)
            handler.postDelayed({ if (scan === callback) stopScan() }, 12_000)
        }.onFailure { stopScan(); refresh(it.localizedMessage) }
    }

    fun stopScan() {
        scan?.let { runCatching { scanner?.stopScan(it) } }
        scan = null; scanner = null
        updates.value = updates.value.copy(scanning = false)
    }

    private fun bleJson(row: BleRow, services: JSONArray?) = JSONObject()
        .put("name", row.title).put("rssi", row.rssi).put("advertisingServices", JSONArray(row.uuids))
        .put("standardMidiService", midiService.toString()).apply { if (services != null) put("services", services) }

    fun inspectBle(key: Int) {
        if (!hasBlePermissions() || active != null || gatt != null) {
            refresh("Cierra el puerto MIDI antes de inspeccionar GATT")
            return
        }
        val peer = blePeers[key] ?: return
        val callback = object : BluetoothGattCallback() {
            override fun onConnectionStateChange(link: BluetoothGatt, status: Int, newState: Int) {
                val ok = status == BluetoothGatt.GATT_SUCCESS && newState == BluetoothProfile.STATE_CONNECTED
                if (ok && runCatching { link.discoverServices() }.getOrDefault(false)) return
                handler.post {
                    if (gatt == link) { gatt = null; link.close(); refresh("No se pudo explorar GATT · $status") }
                }
            }
            override fun onServicesDiscovered(link: BluetoothGatt, status: Int) {
                handler.post {
                    if (gatt != link) return@post
                    val services = JSONArray()
                    if (status == BluetoothGatt.GATT_SUCCESS) for (service in link.services) {
                        val chars = JSONArray()
                        for (ch in service.characteristics) {
                            chars.put(JSONObject().put("uuid", ch.uuid.toString()).put("properties", ch.properties)
                                .put("notifyCapable", ch.properties and BluetoothGattCharacteristic.PROPERTY_NOTIFY != 0)
                                .put("standardMidi", service.uuid == midiService && ch.uuid == midiCharacteristic))
                        }
                        services.put(JSONObject().put("uuid", service.uuid.toString()).put("characteristics", chars))
                    }
                    updates.value = updates.value.copy(bleServices = bleJson(peer.second, services).toString(2),
                        detail = "GATT explorado · propiedades y UUID · sin suscripciones propias")
                    gatt = null
                    link.disconnect()
                    link.close()
                }
            }
        }
        val link = runCatching { peer.first.connectGatt(app, false, callback, BluetoothDevice.TRANSPORT_LE) }.getOrNull()
        if (link == null) { refresh("Android no pudo abrir GATT"); return }
        gatt = link
        handler.postDelayed({
            if (gatt == link) {
                gatt = null; link.disconnect(); link.close(); refresh("Tiempo límite de inspección BLE")
            }
        }, 10_000)
    }

    fun close() {
        closed = true
        stopScan()
        disconnect()
        gatt?.close(); gatt = null
        handler.removeCallbacksAndMessages(null)
        midi?.unregisterDeviceCallback(deviceEvents)
        runCatching { app.unregisterReceiver(usbEvents) }
        scope.cancel()
    }
}

private class OpenMidi(private val device: MidiDevice, private val output: MidiOutputPort) {
    private var input: MidiInputPort? = null
    private var closed = false
    @Synchronized fun write(bytes: ByteArray): Boolean {
        if (closed || device.info.inputPortCount != 1) return false
        return runCatching {
            val port = input ?: device.openInputPort(0)?.also { input = it } ?: return false
            port.send(bytes, 0, bytes.size)
            true
        }.getOrDefault(false)
    }
    @Synchronized fun close() {
        if (closed) return
        closed = true
        runCatching { input?.close() }
        runCatching { output.close() }
        runCatching { device.close() }
    }
}

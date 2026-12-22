package io.github.josxtm.synoptik

import android.content.Context
import android.graphics.Bitmap
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbManager
import android.os.SystemClock.elapsedRealtime
import com.serenegiant.opengl.renderer.RendererHolder
import com.serenegiant.usb.USBMonitor
import com.serenegiant.usb.UVCCamera
import com.serenegiant.usb.UVCParam
import com.serenegiant.usb.Size
import com.serenegiant.utils.UVCUtils
import java.util.concurrent.atomic.AtomicLong
import java.util.concurrent.atomic.AtomicReference
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull

internal data class UsbImage(val image: Bitmap, val received: Long, val stamp: UsbStamp)

private class Connection(val target: UsbDevice, val generation: Long, val gate: UsbPublication) : USBMonitor.OnDeviceConnectListener {
    val opened = CompletableDeferred<USBMonitor.UsbControlBlock?>()
    @Volatile var detached = false

    override fun onAttach(device: UsbDevice) = Unit
    override fun onDetach(device: UsbDevice) {
        if (device == target) {
            gate.invalidate(generation)
            detached = true
            opened.complete(null)
        }
    }
    override fun onDeviceClose(device: UsbDevice, block: USBMonitor.UsbControlBlock) = onDetach(device)
    override fun onDeviceOpen(device: UsbDevice, block: USBMonitor.UsbControlBlock, createNew: Boolean) {
        if (device == target && !detached) opened.complete(block)
    }
    override fun onCancel(device: UsbDevice) {
        if (device == target) opened.complete(null)
    }
    override fun onError(device: UsbDevice, e: USBMonitor.USBException) = onCancel(device)
}

private const val MJPEG = UVCCamera.UVC_VS_FRAME_MJPEG

// Session-local mailbox. Never retain a JNI buffer, queue frames on main or recycle a displayed bitmap.
internal class UsbInbox(private val mode: UsbProfile, private val generation: Long = 0) {
    val latest = AtomicReference<UsbImage?>()
    val callbacks = AtomicLong()

    fun receive(buffer: java.nio.ByteBuffer) {
        val now = elapsedRealtime()
        if (buffer.remaining() != mode.bytes) return
        val sequence = callbacks.incrementAndGet()
        if (latest.get() != null) return
        val image = Bitmap.createBitmap(mode.width, mode.height, Bitmap.Config.ARGB_8888)
        image.copyPixelsFromBuffer(buffer.duplicate())
        image.setHasAlpha(false)
        latest.compareAndSet(null, UsbImage(image, now, UsbStamp(generation, sequence)))
    }
}

// UVCCamera.open() asks this hook for a default before setPreviewSize.
private class StudioCamera(private val detail: Boolean) : UVCCamera(UVCParam()) {
    fun modes() = profiles(supportedSizeList.filter { it.type == MJPEG }.flatMap { size ->
        (size.fpsList + size.fps).map { UsbProfile(size.width, size.height, it) }
    }, detail)

    override fun getSupportedSizeOne(): Size? = modes().firstOrNull()?.let {
        Size(MJPEG, it.width, it.height, it.fps, listOf(it.fps))
    }
}

private suspend fun stream(
    connection: Connection, block: USBMonitor.UsbControlBlock,
    emit: suspend (String, UsbImage?) -> Unit,
) {
    var owned: StudioCamera? = null
    var renderer: RendererHolder? = null
    try {
        withContext(Dispatchers.Main) { owned = StudioCamera(connection.gate.preferDetail) }
        val camera = requireNotNull(owned)
        check(camera.open(block) == 0)
        val mode = camera.modes().firstOrNull {
            try {
                camera.setPreviewSize(it.width, it.height, MJPEG, it.fps)
                true
            } catch (_: IllegalArgumentException) {
                false
            }
        }
        if (mode == null) {
            emit("Sin modo MJPEG compatible hasta 30 fps", null)
            return
        }
        renderer = RendererHolder(mode.width, mode.height, null)
        camera.setPreviewDisplay(renderer.primarySurface)
        val inbox = UsbInbox(mode, connection.generation)
        camera.setFrameCallback(inbox::receive, UVCCamera.PIXEL_FORMAT_RGBX)
        camera.startPreview()
        val control = camera.control
        var controlState = readCameraControls(control)
        connection.gate.controls = controlState
        emit("$mode · esperando imagen", null)
        var sample = elapsedRealtime()
        var last = sample
        var previousCount = 0L
        var rate = "midiendo"
        while (!connection.detached) {
            connection.gate.cameraCommand.getAndSet(null)?.let { command ->
                controlState = applyCameraCommand(control, command)
                if (!connection.detached) connection.gate.controls = controlState
            }
            val now = elapsedRealtime()
            if (now - sample >= 1000) {
                val count = inbox.callbacks.get()
                rate = "${(count - previousCount) * 1000L / (now - sample)} fps recibidos"
                previousCount = count
                sample = now
            }
            val frame = inbox.latest.getAndSet(null)
            if (frame != null && freshUsbFrame(now, frame.received)) {
                last = frame.received
                emit("$mode · $rate", frame)
            } else if (now - last >= 4000) {
                emit("$mode · sin señal. Vuelve a seleccionar USB.", null)
                return
            }
            delay(16)
        }
        emit("Desconectada", null)
    } finally {
        try {
            owned?.destroy(true)
        } finally {
            renderer?.release()
        }
    }
}

internal suspend fun captureUsb(context: Context, model: String, gate: UsbPublication, publish: suspend (String, UsbImage?) -> Unit): Unit =
    withContext(Dispatchers.IO) {
        UVCUtils.init(context)
        val manager = context.getSystemService(UsbManager::class.java)
        suspend fun emit(status: String, image: UsbImage?) = withContext(Dispatchers.Main) {
            publish(status, image)
        }
        while (true) {
            val matches = manager.deviceList.values.filter { it.usbKey() == model }
            val target = matches.singleOrNull()
            if (target == null) {
                emit(if (matches.isEmpty()) "Desconectada · esperando cámara" else "Conecta solo una cámara de este modelo", null)
                delay(300)
                continue
            }
            val connection = Connection(target, gate.begin(), gate)
            val monitor = USBMonitor(context, connection)
            try {
                emit("Esperando permiso USB", null)
                monitor.register()
                monitor.requestPermission(target)
                val block = withTimeoutOrNull(30000) { connection.opened.await() }
                if (!connection.detached) {
                    if (block == null || !manager.hasPermission(target)) {
                        emit("Sin acceso. Vuelve a seleccionar USB.", null)
                    } else {
                        try {
                            stream(connection, block, ::emit)
                        } finally {
                            // destroy(true) closes the camera clone and removes the original from the monitor map.
                            block.close(true)
                        }
                    }
                }
                // Never loop on a denial or a failed negotiation.
                while (!connection.detached && manager.deviceList.containsKey(target.deviceName)) delay(250)
            } finally {
                gate.invalidate(connection.generation)
                monitor.destroy()
            }
            emit("Desconectada", null)
            delay(300)
        }
    }

internal fun UsbDevice.usbKey() = "usb:$vendorId:$productId"

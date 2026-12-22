package io.github.josxtm.synoptik

internal data class UsbStamp(val generation: Long, val sequence: Long)

// Detach may run on a monitor thread during native processing. Serialize the
// last validity check and the UI write with invalidation, never with JNI work.
internal class UsbPublication(private val onLoss: (Long) -> Unit = {}) {
    @Volatile var preferDetail = true
    val cameraCommand = java.util.concurrent.atomic.AtomicReference<CameraCommand?>(null)
    @Volatile var controls = CameraControls()
    private var generation = 0L
    private var active = false
    private var closed = false
    private var last = 0L

    @Synchronized fun begin(): Long {
        check(!closed)
        last = 0
        cameraCommand.set(null)
        controls = CameraControls()
        active = true
        return ++generation
    }

    @Synchronized fun invalidate(id: Long) {
        if (active && generation == id) {
            active = false
            cameraCommand.set(null)
            controls = CameraControls()
            onLoss(id)
        }
    }

    @Synchronized fun close() {
        closed = true
        active = false
        cameraCommand.set(null)
        controls = CameraControls()
    }

    @Synchronized fun clearIfLost(id: Long, clear: () -> Unit) {
        if (!closed && !active && generation == id) clear()
    }

    @Synchronized fun accepts(stamp: UsbStamp) =
        active && stamp.generation == generation && stamp.sequence > last

    @Synchronized fun publish(stamp: UsbStamp, received: Long, now: Long, write: () -> Unit): Boolean {
        if (!accepts(stamp)) return false
        last = stamp.sequence
        if (!freshUsbFrame(now, received)) return false
        write()
        return true
    }
}

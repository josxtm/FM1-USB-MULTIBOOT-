package io.github.josxtm.synoptik

import android.graphics.Color
import androidx.test.ext.junit.runners.AndroidJUnit4
import java.nio.ByteBuffer
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class UsbInboxTest {
    @Test fun copiesBorrowedRgbxOnceAndRectifiesIndependentPanels() {
        val mode = UsbProfile(320, 240, 30)
        val inbox = UsbInbox(mode)
        val buffer = ByteBuffer.allocateDirect(mode.bytes)
        buffer.limit(mode.bytes - 1)
        inbox.receive(buffer)
        assertNull(inbox.latest.get())
        buffer.clear()
        repeat(mode.height) {
            repeat(mode.width) { x ->
                buffer.putInt(if (x < 160) 0xff0000ff.toInt() else 0x0000ffff)
            }
        }
        buffer.rewind()
        inbox.receive(buffer)
        assertEquals(0, buffer.position())
        repeat(mode.bytes / 4) { buffer.putInt(0) }
        buffer.rewind()
        inbox.receive(buffer)
        val frame = requireNotNull(inbox.latest.getAndSet(null)).image
        val (a, b) = defaultRegions(false).map { requireNotNull(rectify(frame, it)) }
        assertEquals(Color.RED, a.getPixel(120, 120))
        assertEquals(Color.BLUE, b.getPixel(120, 120))
        assertEquals(2L, inbox.callbacks.get())
    }
}

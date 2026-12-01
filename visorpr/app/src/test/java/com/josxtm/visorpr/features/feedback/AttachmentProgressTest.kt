package com.josxtm.visorpr.features.feedback

import java.io.InputStream
import org.junit.Test
import org.junit.Assert.*

class AttachmentProgressTest {
    @Test fun nonProgressingProviderRejected() {
        val input=object:InputStream() {
            override fun read():Int=0
            override fun read(b:ByteArray,off:Int,len:Int):Int=0
        }
        assertTrue(runCatching { AttachmentPolicy.readBounded(input) }.isFailure)
    }
}

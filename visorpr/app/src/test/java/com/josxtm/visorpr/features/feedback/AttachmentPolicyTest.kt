package com.josxtm.visorpr.features.feedback
import org.junit.Assert.*
import org.junit.Test
class AttachmentPolicyTest {
    @Test fun utf8TextAccepted() { assertEquals("txt",AttachmentPolicy.extension("text/plain","prueba ñ".toByteArray())) }
    @Test(expected=IllegalArgumentException::class) fun fakeImageRejected() { AttachmentPolicy.extension("image/png","not png".toByteArray()) }
    @Test(expected=IllegalArgumentException::class) fun binaryTextRejected() { AttachmentPolicy.extension("text/plain",byteArrayOf(65,0,66)) }
    @Test(expected=IllegalArgumentException::class) fun sixthFileRejected() {
        AttachmentPolicy.checkBudget(List(5){LocalAttachment("$it",1,"text/plain")},1)
    }
    @Test(expected=IllegalArgumentException::class) fun totalBudgetRejected() {
        AttachmentPolicy.checkBudget(List(2){LocalAttachment("$it",AttachmentPolicy.MAX_FILE,"text/plain")},1)
    }
    @Test(expected=IllegalArgumentException::class) fun oversizedInputRejected() {
        AttachmentPolicy.readBounded(java.io.ByteArrayInputStream(ByteArray(AttachmentPolicy.MAX_FILE.toInt()+1)))
    }
}

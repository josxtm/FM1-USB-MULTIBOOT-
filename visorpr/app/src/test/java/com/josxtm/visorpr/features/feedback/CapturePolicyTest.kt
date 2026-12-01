package com.josxtm.visorpr.features.feedback

import org.junit.Assert.*
import org.junit.Test

class CapturePolicyTest {
    @Test fun tabletCaptureAllowed() { assertTrue(captureSizeAllowed(2560,1600)) }
    @Test fun invalidCaptureRejected() { assertFalse(captureSizeAllowed(0,100)) }
    @Test fun oversizedCaptureRejected() { assertFalse(captureSizeAllowed(4096,4096)) }
    @Test fun excessiveDimensionRejected() { assertFalse(captureSizeAllowed(4097,100)) }
    @Test fun previewBounded() { assertEquals(8,previewSample(4000,3000)) }
    @Test fun smallPreviewNotUpscaled() { assertEquals(1,previewSample(320,200)) }
    @Test fun invalidPreviewRejected() { assertNull(previewSample(-1,500)) }
    @Test fun switchOnlyAfterConfirmedSave() {
        for(state in DraftSaveState.values()) assertEquals(state == DraftSaveState.SAVED_LOCAL,canSwitchDraft(state,false))
    }
    @Test fun switchBlockedWhileAttachmentBusy() { assertFalse(canSwitchDraft(DraftSaveState.SAVED_LOCAL,true)) }
}

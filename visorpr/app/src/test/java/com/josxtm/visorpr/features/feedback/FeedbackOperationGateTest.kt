package com.josxtm.visorpr.features.feedback

import java.util.UUID
import org.junit.Assert.*
import org.junit.Test

class FeedbackOperationGateTest {
    private val origin = FeedbackOperationGate.Origin(UUID.randomUUID(),UUID.randomUUID(),"agenda/PR7")
    @Test fun resultIsSingleUse() {
        val gate=FeedbackOperationGate()
        gate.update(origin)
        val t=gate.begin(FeedbackOperationGate.Kind.CAPTURE)!!
        assertNull(gate.begin(t.kind))
        assertTrue(gate.finish(t))
        assertFalse(gate.finish(t))
    }
    @Test fun oldNoteCannotReceiveNewNoteResult() {
        val gate=FeedbackOperationGate()
        gate.update(origin)
        val t=gate.begin(FeedbackOperationGate.Kind.ATTACH)!!
        gate.update(origin.copy(draft=UUID.randomUUID()))
        assertFalse(gate.finish(t))
    }
    @Test fun changingContextAndReturningStillRejectsOldCapture() {
        val gate=FeedbackOperationGate()
        gate.update(origin)
        val t=gate.begin(FeedbackOperationGate.Kind.CAPTURE)!!
        gate.update(origin.copy(context="relations/PR7"))
        gate.update(origin)
        assertFalse(gate.finish(t))
    }
    @Test fun staleCancellationCannotCancelNewOperation() {
        val gate=FeedbackOperationGate()
        gate.update(origin)
        val t=gate.begin(FeedbackOperationGate.Kind.DICTATION)!!
        gate.invalidate()
        gate.update(origin.copy(editor=UUID.randomUUID()))
        val new=gate.begin(t.kind)!!
        gate.cancel(t)
        assertTrue(gate.finish(new))
    }
    @Test fun noOperationWithoutActiveEditor() {
        val gate=FeedbackOperationGate()
        assertNull(gate.begin(FeedbackOperationGate.Kind.PERMISSION))
        gate.update(origin)
        val t=gate.begin(FeedbackOperationGate.Kind.PERMISSION)!!
        gate.invalidate()
        assertFalse(gate.finish(t))
    }
}

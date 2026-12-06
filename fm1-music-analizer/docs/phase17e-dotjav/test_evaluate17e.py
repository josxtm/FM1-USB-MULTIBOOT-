from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from evaluate17e import analyze,delta,physical,peaks_one,flags,continuation,evaluate

def e(p,on,off):
    return {'p':p,'on':on,'off':off}

class DiagnosticTests(unittest.TestCase):
    def test_equal_cardinality_hides_lost_identity(self):
        ref=[(36,0,.1),(38,.2,.3)]
        a=analyze(ref,[e(36,0,.1)],False)
        b=analyze(ref,[e(38,.2,.3)],False)
        self.assertEqual((delta(a,b)['gained_certain'],delta(a,b)['lost_certain']),(1,1))
    def test_competing_reference_is_not_a_certain_loss(self):
        ref=[(36,.01,.1),(36,.07,.17)]
        a=analyze(ref,[e(36,.04,.13)],False)
        self.assertEqual(a['ambiguity'],{0,1})
        self.assertEqual(a['mandatory'],set())
    def test_gate_error_not_attack_loss(self):
        r=[(36,.1,.2)]
        self.assertEqual(analyze(r,[e(36,.11,.29)],False)['metrics']['tp'],1)
        self.assertEqual(analyze(r,[e(36,.11,.29)],True)['metrics']['tp'],0)
    def test_nms_and_plateau(self):
        m=np.array([.01,.5,.5,.1,.65,.1,.02])
        a,b=peaks_one(m,.25,3,.01)
        self.assertEqual(len(a),2)
        self.assertEqual(len(b),1)
        self.assertAlmostEqual(b[0],.04)
    def test_outside_audio_is_ineligible(self):
        self.assertFalse(physical(e(35,.01,99.)))
        self.assertTrue(physical(e(35,.01,.1)))
    def test_flags_overlap_and_retrigger_are_separate(self):
        ref=[(36,0.,.1),(36,.1,.2)]
        r=flags(ref,[(60,.12,.19)],1)
        self.assertTrue(r['same_pitch_contiguous_retrigger_le_120ms'])
        self.assertTrue(r['cross_role_overlap_gt_20ms'])
        self.assertFalse(r['contiguous_pitch_change'])
    def test_long_note_is_only_compatible_continuation(self):
        ref=[(36,0.,.1),(36,.1,.2)]
        s=[e(36,0,.22)]; a=analyze(ref,s,False)
        self.assertTrue(continuation(ref,s,a,1))
        s=[e(36,0,.11)]; a=analyze(ref,s,False)
        self.assertFalse(continuation(ref,s,a,1))
    def test_bad_seal_blocks_reference(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'seals.json').write_text('{}')
            with patch('evaluate17e.sha') as digest:
                with self.assertRaisesRegex(ValueError,'reference not opened'):
                    evaluate(p,Path('/no-reference'))
                digest.assert_not_called()

if __name__=='__main__':
    unittest.main()

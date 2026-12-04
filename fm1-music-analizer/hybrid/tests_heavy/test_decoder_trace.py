import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from basic_pitch import note_creation
from bp_decoder_trace import trace_decoder
class DecoderTraceTests(unittest.TestCase):
 def test_no_change_and_mask_owner(self):
  frames=np.zeros((80,88),dtype=np.float32);onsets=np.zeros_like(frames)
  frames[10:55,39]=.9; onsets[20,39]=.8;onsets[25,39]=.9
  baseline=note_creation.output_to_notes_polyphonic(frames.copy(),onsets.copy(),.5,.3,11,True,None,None)
  result=trace_decoder(frames,onsets)
  self.assertEqual([(int(a),int(b),int(c),float(d)) for a,b,c,d in baseline],result['decoded_notes'])
  self.assertEqual(frames[10,39],np.float32(.9))
  early=next(x for x in result['candidates'] if x['frame']==20)
  self.assertEqual(early['decision'],'discarded_short_or_masked'); self.assertEqual(early['first_mask_owner'],0)
  self.assertTrue(result['raw_peaks']); self.assertEqual(result['status'],'diagnostic; no correction')
 def test_rejects_bad_shapes_and_nonfinite(self):
  with self.assertRaises(ValueError):trace_decoder(np.zeros((10,2)),np.zeros((10,2)))
  f=np.zeros((20,88));f[0,0]=np.nan
  with self.assertRaises(ValueError):trace_decoder(f,np.zeros_like(f))

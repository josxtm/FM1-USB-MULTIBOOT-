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
 def test_last_writer_and_melodia_ledgers(self):
  f=np.zeros((120,88),dtype=np.float32);o=np.zeros_like(f)
  for p,start,end in ((48,33,88),(47,45,82),(49,60,92)):
   f[start:end,p-21]=.9;o[start,p-21]=.99
  r=trace_decoder(f,o,infer_onsets=False,melodia_trick=False)
  owner_pitch={x['owner_id']:x['pitch'] for x in r['masked_intervals']}
  self.assertEqual([owner_pitch[int(r['last_attack_owner'][i,48-21])] for i in (52,62,70,83)],[47,47,47,49])
  reconstructed=np.full(f.shape,-1,dtype=np.int32)
  for write in r['attack_writes']:reconstructed[write['frame'],write['bin']]=write['owner_id']
  np.testing.assert_array_equal(reconstructed,r['last_attack_owner'])
  first=r['masked_intervals'][0]; span=first['end_frame']-first['start_frame']; b=first['pitch']-21
  self.assertEqual([w['bin'] for w in r['attack_writes'][:span*3]],[b]*span+[b+1]*span+[b-1]*span)
  cases=[([(51,38,62,.7)],136,[(38,61,51)]), ([(51,38,62,.7),(50,40,45,.99)],228,[]), ([(51,38,62,.7),(50,51,71,.7)],136,[(38,61,51)]), ([(21,0,18,.7),(108,99,120,.7)],141,[(0,17,21),(99,118,108)])]
  for spans,writes,expected in cases:
   with self.subTest(spans=spans):
    frames=np.zeros((120,88),dtype=np.float32);onsets=np.zeros_like(frames)
    for pitch,start,end,energy in spans:frames[start:end,pitch-21]=energy
    r=trace_decoder(frames,onsets,infer_onsets=False)
    self.assertEqual(len(r['melodia_writes']),writes)
    self.assertEqual([tuple(x[:3]) for x in r['decoded_notes']],expected)
    self.assertTrue(np.all(r['last_attack_owner']==-1))
    if len(spans)==2 and spans[1][0]==50 and spans[1][1]==40:
     self.assertFalse(r['melodia_attempts'][0]['emitted'])
     self.assertEqual(r['melodia_attempts'][0]['discard_reason'],'duration_at_or_below_minimum')
     self.assertEqual(sum(w['attempt_id']==0 and w['bin']==51-21 and w['old_value']>0 for w in r['melodia_writes']),17)
 def test_candidate_bridge_is_fail_closed(self):
  from bp_decoder_trace import owner_candidates
  frames=np.zeros((80,88),dtype=np.float32);onsets=np.zeros_like(frames)
  frames[10:55,39]=.9;onsets[20,39]=.8;onsets[25,39]=.9
  r=trace_decoder(frames,onsets,infer_onsets=False,melodia_trick=False)
  times=note_creation.model_frames_to_time(len(frames))
  r['original_note_events']=[(float(times[a]),float(times[b]),int(c),float(d),None) for a,b,c,d in r['decoded_notes']]
  c=owner_candidates(r);self.assertEqual(len(c),1);self.assertEqual(c[0]['owner_id'],0);self.assertEqual(c[0]['candidate_frame'],20)
  from run_onset_owner import propose_trace,trace_endings
  stock,proposed,candidates,decisions=propose_trace(r,np.zeros(16000))
  self.assertEqual(len(stock),len(proposed));self.assertEqual(stock,proposed)
  self.assertEqual(stock[0]['pitch'],60);self.assertEqual(stock[0]['end'],proposed[0]['end'])
  ending=trace_endings(r)[0];self.assertEqual(ending['decoder_stage'],'attack')
  self.assertIsNone(ending['note_off']);self.assertIsNone(ending['acoustic_end'])
  self.assertEqual(ending['emitted_end_frame'],r['decoded_notes'][0][1])
  owner_record=next(x for x in r['candidates'] if x['frame']==20)
  owner_record['owner_ambiguous']=True
  self.assertEqual(owner_candidates(r),[])
  owner_record['owner_ambiguous']=False;owner_record['majority_last_owner']=None
  self.assertEqual(owner_candidates(r),[])
  r['original_note_events'][0]=(123.,*r['original_note_events'][0][1:])
  with self.assertRaises(ValueError):owner_candidates(r)

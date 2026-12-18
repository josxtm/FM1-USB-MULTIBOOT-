import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from bp_onset_owner import propose
class OwnerPolicyTests(unittest.TestCase):
 def setUp(self):
  self.x=np.arange(16000)/16000; self.f=440*2**((48-69)/12);self.a=.06*np.sin(2*np.pi*self.f*self.x)*((self.x>=.5)&(self.x<.9));self.notes=[{'pitch':48,'onset':.6,'end':.9,'note_off':.91,'id':'original'}];self.c={'pitch':48,'onset':.5,'reason':'mask','unmasked_frames':25,'owner_pitch':48,'owner_onset':.6}
 def test_transfer_vector_and_preserve_fields(self):
  out,why=propose(self.notes,[self.c],self.a);self.assertEqual(out[0]['onset'],.5);self.assertEqual(out[0]['end'],.9);self.assertEqual(out[0]['note_off'],.91);self.assertEqual(out[0]['id'],'original');self.assertEqual(self.notes[0]['onset'],.6)
 def test_octave_owner_ambiguous_and_repeated_abstain(self):
  for change in ({'owner_pitch':49},{'owner_tie':True},{'onset':.542}):
   out,_=propose(self.notes,[{**self.c,**change}],self.a);self.assertEqual(out,self.notes)
  two=[{'pitch':48,'onset':.5,'end':.555},*self.notes];out,_=propose(two,[self.c],self.a);self.assertEqual(out,two)
 def test_phase_inversion_and_missing_support(self):
  a=self.a.copy();a[(self.x>=.555)&(self.x<.6)]=0;a[self.x>=.6]*=-1
  out,_=propose(self.notes,[self.c],a);self.assertEqual(out,self.notes)
  out,_=propose(self.notes,[{**self.c,'unmasked_frames':0}],self.a);self.assertEqual(out,self.notes)
 def test_transient_and_second_harmonic_abstain(self):
  u=np.maximum(self.x-.6,0);transient=self.a+.55*np.exp(-u/.085)*np.sin(2*np.pi*(self.f*u+105*u*u))*(self.x>=.6)
  harmonic=.075*np.sin(4*np.pi*self.f*self.x)*((self.x>=.5)&(self.x<.9))
  for a in (transient,harmonic):
   out,_=propose(self.notes,[self.c],a);self.assertEqual(out,self.notes)
 def test_two_candidates_ambiguous_and_empty(self):
  # Both candidates occur while the tone is active; a second synthetic candidate
  # is accepted only if it independently passes all acoustic conditions.
  out,_=propose(self.notes,[],self.a);self.assertEqual(out,self.notes)
  alt={**self.c,'onset':.48};a=.06*np.sin(2*np.pi*self.f*self.x)*((self.x>=.48)&(self.x<.9))
  out,log=propose(self.notes,[self.c,alt],a)
  self.assertEqual(sum(d['status']=='eligible' for d in log[0]['candidates']),2);self.assertEqual(out,self.notes);self.assertEqual(log[0]['status'],'abstain_ambiguous')

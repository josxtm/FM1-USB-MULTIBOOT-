import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from phase_coh_release import propose_release
class ReleaseTests(unittest.TestCase):
 def test_original_hann_gain_controls_and_sample_grid(self):
  t=np.arange(32000)/16000;wave=(.13*np.sin(2*np.pi*220*t)+.06*np.sin(4*np.pi*220*t+.4))*((t>=.28)&(t<.84));note={'pitch':57,'onset':.28,'end':1.10}
  for gain in (1,.25,.055,.046,.045,.04,.025,.02,.01):
   with self.subTest(gain=gain):self.assertEqual(propose_release(gain*wave,[note],source_verified=True)[0]['proposed_end'],.85)
  for gain in (.004,.001):
   with self.subTest(gain=gain):self.assertIsNone(propose_release(gain*wave,[note],source_verified=True)[0]['proposed_end'])
  shifted={**note,'end':1.10002}
  candidate=propose_release(wave,[shifted],source_verified=True)[0]['proposed_end']
  self.assertIsNotNone(candidate);self.assertEqual(candidate,round(round(candidate*16000)/16000,5))
 def test_transfer_five_vectors(self):
  t=np.arange(32000)/16000;f=440*2**((57-69)/12)
  def tone(a,b):return (.13*np.sin(2*np.pi*f*t)+.06*np.sin(4*np.pi*f*t+.4))*((t>=a)&(t<b))
  note={'pitch':57,'onset':.28,'end':1.10,'id':'original'}
  self.assertIsNone(propose_release(tone(.28,.84),[note])[0]['proposed_end'])
  self.assertEqual(propose_release(tone(.28,.84),[note],source_verified=True)[0]['proposed_end'],.85)
  self.assertIsNone(propose_release(tone(.28,1.23),[note],source_verified=True)[0]['proposed_end'])
  self.assertIsNone(propose_release(tone(.28,.84)+tone(.91,1.3),[note,{'pitch':57,'onset':.91,'end':1.3}],source_verified=True)[0]['proposed_end'])
  self.assertIsNone(propose_release(tone(.28,.84),[{**note,'end':2.1}],source_verified=True)[0]['proposed_end'])
  fade=tone(.28,1.1)*np.clip((1.1-t)/.25,0,1)
  self.assertIsNone(propose_release(fade,[{**note,'end':1.2}],source_verified=True)[0]['proposed_end'])
  self.assertEqual(note,{'pitch':57,'onset':.28,'end':1.10,'id':'original'})

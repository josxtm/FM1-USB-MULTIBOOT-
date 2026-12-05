import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from compare_engines import compare_rows
class CompareEnginesTests(unittest.TestCase):
 def note(self,p,t,end,role=None):return {'pitch':p,'onset':t,'end':end,'role':role}
 def test_one_to_one_ambiguity_octave_and_preservation(self):
  a=[self.note(48,1.,1.5),self.note(48,1.04,1.2),self.note(60,2.,2.4)]
  b=[self.note(48,1.02,1.6),self.note(48,1.05,1.3),self.note(72,2.01,2.5)]
  before=[dict(e) for e in a+b];r=compare_rows(a,b,'a','b')
  self.assertEqual(len(r['pairs']),2);self.assertEqual(len(r['left_only']),1);self.assertEqual(len(r['right_only']),1)
  self.assertTrue(all(x['ambiguous'] for x in r['pairs']));self.assertEqual(r['octave_candidates'][0]['semitones'],12)
  self.assertTrue(all(x['forced_in_all_maximum_matchings'] is False for x in r['pairs']))
  self.assertTrue(r['overlaps']);self.assertTrue(all('end_aligned' in x for x in r['pairs']))
  self.assertIsNone(r['confidence']);self.assertEqual(r['automatic_selection'],'BLOCKED_FOR_SELECTION');self.assertEqual(a+b,before)
 def test_local_ambiguity_can_still_force_global_matching(self):
  a=[self.note(48,.05,.4),self.note(48,.15,.4)];b=[self.note(48,0.,.4),self.note(48,.1,.4)]
  r=compare_rows(a,b,'a','b',.06)
  self.assertEqual(len(r['pairs']),2)
  self.assertTrue(all(x['forced_in_all_maximum_matchings'] for x in r['pairs']))
 def test_silence_percussion_and_invalid_tolerance(self):
  self.assertEqual(compare_rows([],[],'a','b')['pairs'],[])
  r=compare_rows([self.note(36,.1,.2,'percussion')],[self.note(36,.1,.2)],'a','b')
  self.assertFalse(r['pairs']);self.assertEqual(len(r['left_only']),1)
  with self.assertRaises(ValueError):compare_rows([],[],'a','b',float('nan'))
 def test_rejects_unexpected_archive_member(self):
  import tempfile,wave,zipfile
  from compare_engines import compare_archives
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);wav=p/'a.wav';bad=p/'bad.zip'
   with wave.open(str(wav),'wb') as w:w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(bytes(320))
   with zipfile.ZipFile(bad,'w') as z:z.writestr('../outside','x')
   with self.assertRaisesRegex(ValueError,'estructura ZIP'):compare_archives(wav,bad,bad,p/'out.json')
   self.assertFalse((p/'out.json').exists())

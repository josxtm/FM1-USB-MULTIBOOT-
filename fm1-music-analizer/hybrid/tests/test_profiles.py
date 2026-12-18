import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from profiles import profile
class ProfileTests(unittest.TestCase):
 def test_no_automatic_unvalidated_choice(self):
  self.assertEqual(profile('FAST')['engines'],['basic-pitch'])
  self.assertIn('BLOCKED',profile('BALANCED')['policy'])
  self.assertEqual(profile('MAX PRECISION',baseline='dettato')['baseline'],'dettato')
  with self.assertRaises(ValueError): profile('MAX PRECISION',baseline='unknown')
 def test_execution_modes_require_manual_engine_and_preserve_baseline(self):
  from profiles import execution_mode
  self.assertEqual(execution_mode('PRIVATE ORIGINAL')['status'],'BLOCKED')
  with self.assertRaises(ValueError):execution_mode('HYBRID OPERATIONAL')
  self.assertEqual(execution_mode('HYBRID OPERATIONAL',engine='dettato')['engines'],['dettato'])
  self.assertFalse(execution_mode('EXPERIMENTAL LAB')['baseline_mutation'])
  self.assertFalse(execution_mode('EXPERIMENTAL LAB')['automatic_correction'])

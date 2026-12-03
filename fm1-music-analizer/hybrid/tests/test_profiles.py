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

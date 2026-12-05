import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from practice_transfer import build_events
class PracticeTransferTests(unittest.TestCase):
 def test_unknown_clocks_are_preserved(self):
  rows=[{'pitch':60,'onset':.101,'end':.233,'note_off':None,'audible_end':None,'role':None}]
  result=build_events(rows,16000,'abc')[0]
  self.assertEqual(result['id'],'abc:0');self.assertEqual(result['detected_start_seconds'],.101)
  self.assertIsNone(result['command_end']);self.assertIsNone(result['acoustic_end']);self.assertIsNone(result['confidence']);self.assertIsNone(result['role'])
 def test_invalid_nonfinite_time(self):
  with self.assertRaises(ValueError):build_events([{'pitch':60,'onset':float('nan'),'end':1}],16000,'x')

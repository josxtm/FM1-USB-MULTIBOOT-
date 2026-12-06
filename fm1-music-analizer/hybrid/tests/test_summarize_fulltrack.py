import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from summarize_fulltrack import event_histogram,write_atomic
class FullTrackSummaryTests(unittest.TestCase):
 def test_counts_at_boundaries_without_musical_labels(self):
  bins=event_histogram([{'onset':0},{'onset':29.99},{'onset':30},{'onset':60.1}],61)
  self.assertEqual([x['events'] for x in bins],[2,1,1]);self.assertEqual(bins[-1]['end_seconds'],61);self.assertNotIn('label',bins[0])
 def test_rejects_outside_audio_and_nonfinite(self):
  for onset in (-1,10,float('nan')):
   with self.subTest(onset=onset),self.assertRaises(ValueError):event_histogram([{'onset':onset}],10)
 def test_publication_is_exclusive_and_cleans_temporary_files(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   output=root/'summary.json'
   result={'events':1}
   write_atomic(output,result)
   with self.assertRaises(FileExistsError):
    write_atomic(output,{'events':2})
   self.assertEqual(json.loads(output.read_bytes()),result)
   self.assertEqual(list(root.iterdir()),[output])

import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluate_tectonic import scoped_score
class TectonicEvaluationTests(unittest.TestCase):
 def test_partial_reference_guard_and_unscored_percussion(self):
  refs=[[60,.2,.3,7],[62,1.,1.4,8]]
  events=[{'pitch':60,'onset':.51,'end':.7,'role':None},{'pitch':62,'onset':1.,'end':1.4,'role':None},{'pitch':36,'onset':1.,'end':1.1,'role':'percussion'}]
  result=scoped_score(refs,events,3.)
  self.assertEqual(result['reference_scored'],1);self.assertEqual(result['percussion_labeled_events'],1);self.assertEqual(result['metrics']['onset'],{'tp':1,'fp':1,'fn':0,'precision':.5,'recall':1.,'f1':2/3})
 def test_excluded_only_match_and_ambiguous_boundary(self):
  excluded=[60,.48,.6,7];scored=[62,1.,1.4,8];event={'pitch':60,'onset':.51,'end':.6,'role':None}
  result=scoped_score([excluded,scored],[event],3.)
  self.assertEqual(result['excluded_reference_only_matches'],1);self.assertEqual(result['events_scored'],0)
  result=scoped_score([excluded,[60,.50,.6,7],scored],[event],3.)
  self.assertEqual(result['excluded_reference_only_matches'],0);self.assertEqual(result['events_scored'],1)

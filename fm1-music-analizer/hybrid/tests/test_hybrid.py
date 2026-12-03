import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hybrid import Event, consensus, evaluate

def e(p=60, t=0, end=1, engine='a'):
    return Event(p, t, end, engine)

class HybridTests(unittest.TestCase):
    def test_invalid(self):
        for args in [(128,0,1), (60,1,1), (60,0,float('nan'))]:
            with self.assertRaises(ValueError): e(*args)
    def test_consensus_requires_distinct_engines(self):
        result = consensus([e(),e(t=.01),e(t=.02,engine='b'),e(72,engine='c')])
        self.assertEqual(len(result['accepted']), 1)
        self.assertEqual(len(result['abstained']), 2)
        self.assertIsNone(result['accepted'][0]['event']['note_off'])
    def test_matching_is_maximum_and_one_to_one(self):
        r = [e(t=.04),e(t=0)]
        p = [e(t=.02),e(t=.08)]
        result = evaluate(r,p,onset_tolerance=.045)
        self.assertEqual((result['tp'],result['fp'],result['fn']), (2,0,0))
        self.assertEqual(evaluate([e()],[e(),e()])['fp'],1)
    def test_offset_and_empty(self):
        self.assertEqual(evaluate([e()],[e(end=.5)],offset_tolerance=.05)['tp'],0)
        self.assertIsNone(evaluate([],[])['f1'])

if __name__ == '__main__': unittest.main()

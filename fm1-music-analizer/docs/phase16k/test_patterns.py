from collections import Counter
import unittest

import numpy as np

from evaluate import counts
from patterns import clock, patterns, physical, repeats

def note(step,p=36):
    return p,step*.125,step*.125+.06

class Tests(unittest.TestCase):
    def test_silence_abstains(self):
        self.assertIsNone(clock(np.zeros((8000,2)),1000,[i*.5 for i in range(16)]))

    def test_very_sparse_click_clock_abstains(self):
        a=[i*.5 for i in range(24)]
        x=np.zeros((12000,2))
        for t in a:
            x[int(t*1000)+5:int(t*1000)+25,0]=1
        self.assertIsNone(clock(x,1000,a))

    def test_continuous_rhythmic_clock(self):
        a=[i*.5 for i in range(24)]
        t=np.arange(12000)/1000
        y=np.sin(2*np.pi*100*t)*np.exp(3*np.cos(2*np.pi*2*t))
        c=clock(np.column_stack([y,y]),1000,a)
        self.assertEqual(c['bpm'],120)
        self.assertTrue(c['accepted'])

    def test_exact_repeat(self):
        b,bad,_=patterns([note(j) for j in (0,4,16,20)],120,4,0)
        self.assertEqual(len(repeats(b,bad)),1)

    def test_wrong_pitch_does_not_repeat(self):
        b,bad,_=patterns([note(0),note(4),note(16),note(20,37)],120,4,0)
        self.assertEqual(repeats(b,bad),[])

    def test_mute_and_one_step_not_repeat(self):
        for sequence in ([],[note(0),note(16)]):
            b,bad,_=patterns(sequence,120,4,0)
            self.assertEqual(repeats(b,bad),[])

    def test_off_grid_and_double_attack_abstain(self):
        b,bad,s=patterns([note(0),note(4),note(0),(36,2.06,2.2)],120,4,0)
        self.assertEqual((bad,s['off_grid'],s['duplicate']),({0,1},1,1))
        self.assertEqual(repeats(b,bad),[])

    def test_physical_gate(self):
        self.assertEqual(physical([note(0),note(32),(36,-.01,.04),(36,0,float('nan'))],4),[note(0)])

    def test_step_error_subtypes_do_not_erase_omissions(self):
        r=Counter([(0,36),(5,37),(10,38)])
        e=Counter([(0,36),(5,45),(11,38)])
        self.assertEqual(counts(r,e),{'correct':1,'omitted':2,'added':2,'pitch_substitution':1,'rhythmic_neighbor':1})

    def test_identical_repeated_omission_not_truth(self):
        stock=[note(i) for i in (0,4,16,20)]
        ref=stock+[note(8),note(24)]
        p,b,_=patterns(stock,120,4,0)
        q,c,_=patterns(ref,120,4,0)
        self.assertEqual(len(repeats(p,b)),len(repeats(q,c)))
        self.assertNotEqual(repeats(p,b),repeats(q,c))

if __name__=='__main__':
    unittest.main()

import unittest
import numpy as np
from clock17d import novelty,estimate,clock_from_novelty,correlate,best
from evaluate17d import classify

def pulses(bpm,sec=24,amp=None):
    a=np.zeros(sec*100)
    for i,t in enumerate(np.arange(.1,sec,60/bpm)):
        if int(t*100)+2<len(a):
            k=int(round(t*100))
            a[k:k+2]=([1.,.5] if amp is None else amp(i))
    return a

class ClockQA(unittest.TestCase):
    def test_silence_abstains(self):
        r=estimate(16000,np.zeros((16000*12,2)))
        self.assertFalse(r['accepted'])
        self.assertEqual(r['reason'],'INSUFFICIENT_ACTIVITY_OR_DURATION')

    def test_exact_pulse_with_small_perturbation(self):
        result=clock_from_novelty(pulses(128),.01)
        self.assertTrue(result['accepted'])
        self.assertLessEqual(abs(result['bpm']-128),1)
        self.assertLessEqual(result['half_spread_bpm'],2)

    def test_membership_indices_and_aliases_separate(self):
        r=clock_from_novelty(pulses(125),.01)
        self.assertEqual(r['prior_bpm'],[100,160])
        self.assertEqual(set(r['alias_peaks']),{'half','double'})
        self.assertAlmostEqual(r['alias_peaks']['half']['bpm'],62.5,delta=2)
        self.assertAlmostEqual(r['alias_peaks']['double']['bpm'],250,delta=2)

    def test_multiple_and_submultiple_metric(self):
        self.assertEqual(classify(250,126)['state'],'DOUBLE')
        self.assertEqual(classify(70,140)['state'],'HALF')
        self.assertEqual(classify(None,140)['state'],'ABSTAIN')
        self.assertEqual(classify(138,140)['state'],'WITHIN_2')

    def test_short_section_does_not_get_second_opinion(self):
        r=clock_from_novelty(pulses(125,sec=8),.01)
        self.assertFalse(r['accepted'])

    def test_changing_tempo_abstains(self):
        y=np.r_[pulses(110,sec=16),pulses(145,sec=16)]
        r=clock_from_novelty(y,.01)
        self.assertFalse(r['accepted'])
        self.assertGreater(r['half_spread_bpm'],2)

    def test_channel_exchange_and_gain_invariant(self):
        sr=16000
        a=np.zeros((sr*12,2))
        t=np.arange(128)/sr
        for i,k in enumerate(range(3000,len(a)-128,7500)):
            a[k:k+128,i%2]=np.sin(2*np.pi*440*t)*np.hanning(128)
        u,dt,_=novelty(a,sr)
        v,dt2,_=novelty(a[:,::-1]*.4,sr)
        self.assertEqual(dt,dt2)
        np.testing.assert_allclose(u,v,atol=1e-12)

    def test_reject_nonfinite(self):
        a=np.zeros((16000*5,2));a[0,0]=np.nan
        with self.assertRaises(ValueError):
            estimate(16000,a)

if __name__=='__main__':
    unittest.main()

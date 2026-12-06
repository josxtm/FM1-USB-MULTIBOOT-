import unittest
import numpy as np
from separator import joint_masks,select,split
from evaluate import note_score,si_sdr

class Test307(unittest.TestCase):
    def test_select_and_abstain(self):
        def rows(p,n=8):
            return [(p,i*.5,i*.5+.2) for i in range(n)]
        self.assertEqual(select([rows(36),rows(72),rows(76,4)]),{"grave":0,"melodico":1})
        self.assertEqual(select([rows(36),rows(36)]),{})
    def test_no_assignment_of_identical_masks(self):
        a=np.array([[.9,1.,0.]],np.float32)
        m=joint_masks([a,a])
        self.assertTrue(all(not np.any(x) for x in m))
    def test_reasonable_partition(self):
        m=joint_masks([np.array([[.9,0.,.9,1.]]),np.array([[.1,.9,.8,1.]])])
        self.assertTrue(np.all(np.sum(m,axis=0)<=1))
        self.assertTrue(np.all(m[0][0,2:]==0) and np.all(m[1][0,2:]==0))
        self.assertTrue(m[0][0,0]>.95 and m[1][0,1]>.95)
    def test_silence_and_exact_residual(self):
        r=[[(40,0.,.5)]]
        for x in (np.zeros((22050,2),np.float32),np.random.default_rng(42).standard_normal((22050,2)).astype(np.float32)):
            y,z=split(x,44100,r,{"grave":0})
            self.assertEqual(y["grave"].shape,x.shape)
            np.testing.assert_allclose(z+y["grave"],x,atol=5e-7,rtol=0)
            if not np.any(x):
                self.assertFalse(np.any(y["grave"]))
    def test_output_must_match_attack_and_end(self):
        ref=[(40,.15,.25),(40,.3,.45)]
        est=[(40,.15,.47),(40,.30,.45)]
        self.assertEqual(note_score(ref,est,False)[1]["matched"],2)
        self.assertEqual(note_score(ref,est,True)[1]["matched"],1)
    def test_sisdr_order(self):
        r=np.random.default_rng(1)
        s=r.normal(size=(500,2))
        u=r.normal(size=(500,2))
        self.assertGreater(si_sdr(s+.3*u,s),si_sdr(s+u,s)+8)
    def test_shared_harmonic_not_assigned_as_two_sources(self):
        x=np.sin(2*np.pi*440*np.arange(22050)/44100).astype(np.float32)
        stereo=np.column_stack((x,x))
        estimates,res=split(stereo,44100,[[(69,0.,.5)],[(69,0.,.5)]],{"grave":0,"melodico":1})
        self.assertFalse(any(np.any(estimate) for estimate in estimates.values()))
        np.testing.assert_array_equal(res,stereo)

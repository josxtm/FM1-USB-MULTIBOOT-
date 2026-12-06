import unittest
import numpy as np
from phase17f import RATE, fixture, proposals


class PhaseChecks(unittest.TestCase):
    def test_equal_observation_counterexample(self):
        for i in range(24):
            a=fixture('continuous_gate',i)
            b=fixture('gain_modulation',i)
            np.testing.assert_array_equal(a[0], b[0])
            self.assertEqual(a[1:], b[1:])

    def test_no_anchor_no_emission(self):
        x=fixture('reset_gate',0)[0]
        self.assertEqual(proposals(x[:,None],RATE,[]),[])

    def test_zero_no_emission(self):
        x=np.zeros((6000,2))
        self.assertEqual(proposals(x,RATE,[{'p':43,'on':.03,'off':.4}]),[])

    def test_no_emission_for_too_short_input(self):
        x=np.zeros((100,1))
        self.assertEqual(proposals(x,RATE,[{'p':40,'on':0,'off':.009}]),[])

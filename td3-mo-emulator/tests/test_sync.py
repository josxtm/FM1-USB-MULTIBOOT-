import unittest
from td3mo.sync import clock_trace, midi_clock, control_trace

class SyncTests(unittest.TestCase):
    def test_clock_120(self):
        t = clock_trace(96000)
        self.assertEqual(t, list(range(0, 96000, 1000)))
        self.assertEqual(len(t), 96)
    def test_no_accumulated_drift(self):
        from fractions import Fraction
        t = clock_trace(441000, 44100, 137)
        interval = Fraction(60*44100, 137*24)
        self.assertTrue(all(abs(Fraction(x)-i*interval)<=Fraction(1,2) for i,x in enumerate(t)))
    def test_transport(self):
        t = midi_clock(48000)
        self.assertEqual(t[0], [0, 0xFA])
        self.assertEqual(t[1], [0, 0xF8])
        self.assertEqual(t[-1], [48000, 0xFC])
    def test_ppq(self):
        self.assertEqual(len(clock_trace(48000, ppq=48)), 96)
        self.assertEqual(len(clock_trace(48000, ppq=2)), 4)
    def test_control(self):
        s = [dict(sample=0,samples=10,note=36,gate=True,accent=True,slide=False,trigger=True),dict(sample=10,samples=10,note=48,gate=True,accent=False,slide=True,trigger=False)]
        t = control_trace(s)
        self.assertEqual([x['pitch_target_octaves'] for x in t], [0,1,1])
        self.assertTrue(t[1]['slide'])
        self.assertFalse(t[-1]['gate'])
        self.assertEqual(t[-1]['sample'],20)
    def test_invalid(self):
        with self.assertRaises(ValueError): clock_trace(0)
        with self.assertRaises(ValueError): clock_trace(48000, ppq=1)
        with self.assertRaises(ValueError): control_trace([dict(sample=1,samples=3,note=36,gate=True,accent=False,slide=False,trigger=True)])

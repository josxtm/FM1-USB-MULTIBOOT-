import unittest
import struct
from td3mo.virtual import schedule
from td3mo.reference import render

class ReferenceTests(unittest.TestCase):
    def test_silence(self):
        s = schedule([{'time':'rest'}],sample_rate=16000)
        self.assertEqual(render(s,16000),bytes(4000))
    def test_render_determinism(self):
        s = schedule([{'time':'note','note':36},{'time':'rest'}],sample_rate=16000)
        a = render(s,16000); b = render(s,16000)
        self.assertEqual(a,b); self.assertEqual(len(a),8000)
        peak = max(abs(x[0]) for x in struct.iter_unpack('<h',a))
        self.assertTrue(100 < peak < 32767)
        self.assertNotEqual(a,render(s,16000,sub=1))
        self.assertNotEqual(a,render(s,16000,cutoff=.9))
    def test_invalid_controls(self):
        with self.assertRaises(ValueError): render([],cutoff=2)

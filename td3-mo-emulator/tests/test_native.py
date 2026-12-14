import unittest
from td3mo.native import request_text

class NativeContractTests(unittest.TestCase):
    def setUp(self):
        self.s = [dict(sample=0,samples=10,note=36,gate=True,accent=True,slide=False,trigger=True)]
    def test_request(self):
        payload, n = request_text(self.s)
        self.assertEqual(n,10)
        self.assertEqual(payload.decode().splitlines()[0],'TD3MO1 48000 1')
        self.assertEqual(len(payload.decode().splitlines()[1].split()),20)
        self.assertEqual(payload.decode().splitlines()[2],'10 36 1 1 0 1')
    def test_invalid_controls(self):
        for c in ({'muffler':.5},{'cutoff':float('nan')},{'unknown':0},{'subOsc':2}):
            with self.assertRaises(ValueError): request_text(self.s,controls=c)
    def test_invalid_segment(self):
        for update in ({'sample':1},{'gate':False},{'note':128},{'samples':0}):
            with self.assertRaises(ValueError): request_text([self.s[0]|update])

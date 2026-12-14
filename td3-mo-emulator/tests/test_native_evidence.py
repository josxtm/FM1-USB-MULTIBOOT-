import copy
import unittest
from td3mo.native_evidence import check_native, DEFAULTS

PIN = 'a'*64

class NativeEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.request = {'controls': {'subOsc': .5}}
        self.report = dict(sample_rate=48000, samples=96000, clipped_samples=0, backend=dict(kind='external_native_unverified', calibrated=False, executable_sha256=PIN, controls=DEFAULTS|self.request['controls'], f32le_sha256='b'*64, peak_f32=.25))
    def test_valid(self):
        r = check_native(self.report,self.request,PIN)
        self.assertFalse(r['f32_bytes_verified']); self.assertFalse(r['executable_bytes_verified']); self.assertFalse(r['calibrated'])
    def test_missing_wrong_pin(self):
        for pin in (None,'c'*64,'invalid'):
            with self.assertRaises(ValueError): check_native(self.report,self.request,pin)
    def test_controls(self):
        for key,val in [('subOsc',0),('muffler',.5),('cutoff',float('nan'))]:
            r=copy.deepcopy(self.report); r['backend']['controls'][key]=val
            with self.assertRaises(ValueError): check_native(r,self.request,PIN)
    def test_clipping(self):
        self.report['backend']['peak_f32']=2
        with self.assertRaises(ValueError): check_native(self.report,self.request,PIN)
        self.report['clipped_samples']=1
        self.assertEqual(check_native(self.report,self.request,PIN)['kind'],'external_native_unverified')
    def test_false_calibration(self):
        self.report['backend']['calibrated']=True
        with self.assertRaises(ValueError): check_native(self.report,self.request,PIN)
    def test_invalid_f32(self):
        self.report['backend']['f32le_sha256']='bad'
        with self.assertRaises(ValueError): check_native(self.report,self.request,PIN)
    def test_bad_rate(self):
        self.report['sample_rate']=8000
        with self.assertRaises(ValueError): check_native(self.report,self.request,PIN)

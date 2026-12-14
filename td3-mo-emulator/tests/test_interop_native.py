import json
import tempfile
import unittest
import wave
import struct
from pathlib import Path
from td3mo.interop import inspect, sha
from td3mo.native_evidence import DEFAULTS

PIN = 'a'*64

class InteropNativeTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root=Path(temp.name); self.request=self.root/'request.json'
        self.request.write_text('{}')
        self.trace=dict(schema='td3mo.trace.v1',electrical_levels_verified=False,sample_rate=48000,samples=4,midi_notes=[],midi_transport=[[0,250],[0,248],[4,252]],sync_ppq=24,sync_pulse_samples=[0],logical_controls=[dict(sample=0,pitch_target_octaves=0,gate=False,accent=False,slide=False,trigger=False)])
        (self.root/'trace.json').write_text(json.dumps(self.trace))
        with wave.open(str(self.root/'audio.wav'),'wb') as w:
            w.setparams((1,2,48000,0,'NONE','not compressed')); w.writeframes(struct.pack('<4h',0,8192,-8192,0))
        self.report=dict(schema='td3mo.session.v1',hardware_access=False,backend=dict(kind='external_native_unverified',calibrated=False,executable_sha256=PIN,controls=DEFAULTS,f32le_sha256='b'*64,peak_f32=.25),request_sha256=sha(self.request.read_bytes()),sample_rate=48000,samples=4,peak_pcm16=8192,clipped_samples=0,artifacts={n:sha((self.root/n).read_bytes()) for n in ('audio.wav','trace.json')})
    def verify(self,pin=PIN):
        raw=json.dumps(self.report).encode(); (self.root/'report.json').write_bytes(raw)
        return inspect(self.root,self.request,sha(raw),pin)
    def test_native_scope(self):
        result=self.verify(); self.assertFalse(result['emulator_lab']['native_v1_eligible']); self.assertFalse(result['native_evidence']['executable_bytes_verified']); self.assertEqual(result['transport_tx_attempts'],0)
    def test_reference_compatibility(self):
        self.report['backend']=dict(kind='reference_approximation',calibrated=False)
        self.assertNotIn('native_evidence',self.verify(None))
        with self.assertRaises(ValueError): self.verify()
    def test_peak_mismatch(self):
        self.report['peak_pcm16']=8191
        with self.assertRaises(ValueError): self.verify()
    def test_float_peak_mismatch(self):
        self.report['backend']['peak_f32']=.5
        with self.assertRaises(ValueError): self.verify()
    def test_no_native_pin(self):
        with self.assertRaises(ValueError): self.verify(None)

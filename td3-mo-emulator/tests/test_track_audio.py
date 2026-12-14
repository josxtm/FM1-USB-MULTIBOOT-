import copy
import io
import struct
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
from td3mo.panel import Panel
from td3mo.track_audio import render_trace, digest


class TrackAudioTests(unittest.TestCase):
    def setUp(self):
        self.trace=Panel({(0,0):dict(steps=[dict(time='note',note=36),dict(time='rest')],triplet=False)}).preview(sample_rate=8000)
    def test_reference_wav(self):
        wav,r=render_trace(self.trace,8000,'reference')
        self.assertEqual(r['samples'],2000); self.assertGreater(r['peak_pcm16'],0); self.assertEqual(r['wav_sha256'],digest(wav))
        with wave.open(io.BytesIO(wav)) as w: self.assertEqual((w.getframerate(),w.getnchannels(),w.getnframes()),(8000,1,2000))
        self.assertEqual((wav,r),render_trace(self.trace,8000,'reference'))
    def test_wrong_midi_and_geometry(self):
        for field in ('midi','segments'):
            t=copy.deepcopy(self.trace); t[field]=[]
            with self.assertRaises(ValueError): render_trace(t,8000,'reference')
    def test_invalid_scope(self):
        t=copy.deepcopy(self.trace); t['hardware_access']=True
        with self.assertRaises(ValueError): render_trace(t,8000,'reference')
    def test_missing_native_no_fallback(self):
        trace=Panel({(0,0):dict(steps=[dict(time='note',note=36)],triplet=False)}).preview(sample_rate=48000)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError): render_trace(trace,48000,'native',executable=Path(d)/'missing')
    def test_native_conversion_stub(self):
        # Explicit test double: checks conversion only; never executes a DSP.
        trace=Panel({(0,0):dict(steps=[dict(time='note',note=36)],triplet=False)}).preview(sample_rate=48000)
        n=sum(s['samples'] for s in trace['segments'])
        f32=struct.pack('<f',1.25)+bytes((n-1)*4)
        with tempfile.TemporaryDirectory() as d:
            exe=Path(d)/'stub'; exe.write_bytes(b'not executable')
            with patch('td3mo.track_audio.native.render_native',return_value=f32):
                _,r=render_trace(trace,48000,'native',executable=exe)
        self.assertEqual(r['clipped_samples'],1); self.assertEqual(r['peak_pcm16'],32767); self.assertEqual(r['backend']['kind'],'external_native_unverified')
    def test_reject_controls(self):
        for c in ({'cutoff':float('nan')},{'square':1},{'overdrive':.5}):
            with self.assertRaises(ValueError): render_trace(self.trace,8000,'reference',controls=c)
    def test_rate_mismatch(self):
        with self.assertRaises(ValueError): render_trace(self.trace,16000,'reference')

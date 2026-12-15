import hashlib
from pathlib import Path
import tempfile
import unittest
import numpy as np
from pcm_adapter import prepare

class LoopTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.output = self.root / 'out'

    def source(self, ch, frames, rate=48000, offset=0):
        p = self.root / f'input{ch}.f32'
        raw = (.001 * np.sin(np.arange(frames)*2*np.pi*300/rate)).astype('<f4').tobytes()
        p.write_bytes(raw)
        return dict(channel=ch, path=str(p), sha256=hashlib.sha256(raw).hexdigest(), container='raw', format='f32le', rate=rate, lanes=1, frames=frames, map=[0] if ch <= 2 else [0,0], gain=1, offset_frames=offset)

    def test_equal_after_resampling(self):
        r = prepare([self.source(1,48000),self.source(3,44100,44100)],self.output)
        self.assertEqual([x['output_frames'] for x in r['sources']],[48000,48000])
        self.assertEqual((self.output/'channel-1.f32').stat().st_size,384000)
        self.assertEqual((self.output/'channel-3.f32').stat().st_size,384000)

    def test_original_short_loop_rejected(self):
        self.reject([self.source(1,2400),self.source(3,44160,44100)])

    def test_tiled_loop_still_rejected(self):
        self.reject([self.source(1,48000),self.source(3,44160,44100)])

    def test_offset_mismatch_rejected(self):
        self.reject([self.source(1,48000),self.source(3,48000,offset=1)])

    def test_single_short_loop_allowed(self):
        r=prepare([self.source(1,2400)],self.output)
        self.assertEqual(r['sources'][0]['output_frames'],2400)

    def test_explicit_offset_alignment(self):
        r=prepare([self.source(1,48000),self.source(3,47900,offset=100)],self.output)
        self.assertEqual([x['output_frames'] for x in r['sources']],[48000,48000])
        self.assertEqual((self.output/'channel-3.f32').read_bytes()[:800],b'\0'*800)

    def reject(self,sources):
        with self.assertRaisesRegex(ValueError,'incompatible loop lengths'):
            prepare(sources,self.output)
        self.assertFalse(self.output.exists())
        for spec in sources:
            self.assertEqual(hashlib.sha256(Path(spec['path']).read_bytes()).hexdigest(),spec['sha256'])

if __name__=='__main__': unittest.main()

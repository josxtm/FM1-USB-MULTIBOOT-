import tempfile
from pathlib import Path
import unittest

import numpy as np
from scipy.io import wavfile

from expand import read_wave, inspect, project
from manual import grid

class Tests(unittest.TestCase):
    def test_lossless_pcm16_scaling_no_rewrite(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'pcm.wav'
            src=np.array([[-32768,32767],[-1,1],[0,2]],dtype=np.int16)
            wavfile.write(f,44100,src)
            baseline=f.read_bytes()
            r,x,fmt=read_wave(f)
            self.assertEqual((r,fmt),(44100,'PCM16'))
            np.testing.assert_array_equal(x*32768,src)
            self.assertEqual(f.read_bytes(),baseline)

    def test_no_float_clipping_or_pcm32_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'test.wav'
            src=np.array([[1.25,-1.11]],dtype=np.float32)
            wavfile.write(f,48000,src)
            np.testing.assert_array_equal(read_wave(f)[1],src)
            wavfile.write(f,48000,np.zeros((4,2),dtype=np.int32))
            with self.assertRaises(ValueError):
                read_wave(f)

    def test_partial_does_not_invent_step(self):
        a=[(j,36,j,j/8) for j in range(4)]
        b=[a,a[:3]]
        self.assertEqual(inspect(b,set())[0]['shape'],'PARTIAL')
        self.assertEqual(len(b[1]),3)

    def test_duplicate_is_ambiguous(self):
        r=[(36,.1,.2),(36,.101,.21),(38,2.1,2.2)]
        b,flags,_=project(r,(28,47),120,4,0)
        self.assertTrue(flags)
        self.assertEqual(inspect(b,flags)[0]['shape'],'AMBIGUOUS')

    def test_grid_sizes_no_durations_or_velocity(self):
        a=[(0,36,0,0.),(4,37,1,.5)]
        for n in (1,2,4):
            s={'bars':[a]*(2*n),'bad_bars':[],'sample_rate':44100,'clock':{'bpm':120},
               'target_wave_sha256':'test','target_emissions_sha256':'test',
               'clock_wave_sha256':'test','clock_emissions_sha256':'test'}
            g=grid(s,0,n)
            self.assertEqual(len(g['steps']),16*n)
            self.assertIsNone(g['steps'][0]['notes'][0]['duration'])
            self.assertIsNone(g['steps'][0]['notes'][0]['velocity'])
            s['bad_bars']=[0]
            with self.assertRaises(ValueError):
                grid(s,0,n)

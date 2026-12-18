import sys,tempfile,unittest,wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
try:
 import soundfile, numpy as np
except ImportError:
 soundfile=np=None
from activation_inference import iter_native_wav
@unittest.skipIf(soundfile is None,'soundfile and numpy required')
class NativeStreamTests(unittest.TestCase):
 def test_mono_stereo_window_and_padding(self):
  for channels in (1,2):
   with self.subTest(channels=channels),tempfile.TemporaryDirectory() as d:
    p=Path(d)/'a.wav'; raw=np.arange(100*channels,dtype=np.int16).reshape(100,channels)
    with wave.open(str(p),'wb') as w: w.setparams((channels,2,22050,0,'NONE','not compressed'));w.writeframes(raw.astype('<i2').tobytes())
    mono=raw.astype(np.float32)/32768
    mono=np.mean(mono,axis=1) if channels==2 else mono[:,0]
    pad=np.concatenate([np.zeros(10,dtype=np.float32),mono]); windows=list(iter_native_wav(p,sample_rate=22050,window_samples=50,hop=30,prefix=10))
    for i,(a,_) in enumerate(windows):
     expected=np.pad(pad[i*30:i*30+50],(0,max(0,50-len(pad[i*30:i*30+50]))))
     np.testing.assert_array_equal(a[:,0],expected)
 def test_non_native_rate_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.wav'
   with wave.open(str(p),'wb') as w: w.setparams((1,2,44100,0,'NONE','not compressed'));w.writeframes(bytes(200))
   with self.assertRaises(ValueError):list(iter_native_wav(p,sample_rate=22050,window_samples=50,hop=30,prefix=10))

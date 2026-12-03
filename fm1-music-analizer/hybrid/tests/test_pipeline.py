import sys, tempfile, unittest, wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline import check_wav, digest

class PipelineInputTests(unittest.TestCase):
    def test_valid_and_invalid_wav(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'audio.wav'
            with wave.open(str(p),'wb') as w:
                w.setparams((1,2,22050,100,'NONE','not compressed')); w.writeframes(bytes(200))
            self.assertEqual(check_wav(p)['frames'],100)
            self.assertEqual(len(digest(p)),64)
            p.write_bytes(b'not a wave')
            with self.assertRaises((wave.Error,EOFError)): check_wav(p)
    def test_truncated_wav(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'audio.wav'
            with wave.open(str(p),'wb') as w:
                w.setparams((1,2,22050,100,'NONE','not compressed')); w.writeframes(bytes(200))
            p.write_bytes(p.read_bytes()[:-10])
            with self.assertRaises(ValueError): check_wav(p)

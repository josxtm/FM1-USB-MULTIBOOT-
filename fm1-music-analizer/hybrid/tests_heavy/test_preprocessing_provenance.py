import hashlib,os,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
@unittest.skipUnless(os.environ.get('FM1_BP_MODEL') and os.environ.get('FM1_BP_WAV'),'local model and WAV required')
class ProvenanceTests(unittest.TestCase):
 def test_model_pcm_hash_and_loader_restoration(self):
  import librosa,numpy as np,basic_pitch.inference as inference
  from adapters import BasicPitchONNX
  model=os.environ['FM1_BP_MODEL'];wav=os.environ['FM1_BP_WAV'];digest=hashlib.sha256(Path(model).read_bytes()).hexdigest()
  adapter=BasicPitchONNX(model,digest);original=inference.librosa;adapter.transcribe_raw(wav)
  self.assertIs(inference.librosa,original)
  pcm,rate=librosa.load(wav,sr=22050,mono=True);meta=adapter.preprocessing
  self.assertEqual(meta['model_pcm_sha256'],hashlib.sha256(np.asarray(pcm,dtype='<f4').tobytes()).hexdigest())
  self.assertEqual(meta['model_pcm_samples'],len(pcm));self.assertEqual(meta['target_rate'],rate);self.assertEqual(meta['model_sha256'],digest)

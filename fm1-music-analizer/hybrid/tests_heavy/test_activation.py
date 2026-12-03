"""Opt-in real inference parity; inputs and model remain external."""
import hashlib,os,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from activation_inference import transcribe_global
from adapters import BasicPitchONNX

@unittest.skipUnless(os.environ.get('FM1_BP_MODEL') and os.environ.get('FM1_BP_WAV'), 'local model and WAV required')
class ActivationParity(unittest.TestCase):
 def test_exact_upstream_events(self):
  model=os.environ['FM1_BP_MODEL']; wav=os.environ['FM1_BP_WAV']
  original=BasicPitchONNX(model,'local').transcribe(wav)
  actual,_=transcribe_global(wav,model,hashlib.sha256(Path(model).read_bytes()).hexdigest())
  self.assertEqual([(e.pitch,e.onset,e.end,e.raw_score) for e in actual],[(e.pitch,e.onset,e.end,e.raw_score) for e in original])
 def test_model_reuse_preserves_events(self):
  model=os.environ['FM1_BP_MODEL']; wav=os.environ['FM1_BP_WAV']
  adapter=BasicPitchONNX(model,'local')
  first=adapter.transcribe(wav); loaded=adapter._model; second=adapter.transcribe(wav)
  self.assertIs(adapter._model,loaded)
  self.assertEqual([(e.pitch,e.onset,e.end,e.raw_score) for e in first],[(e.pitch,e.onset,e.end,e.raw_score) for e in second])

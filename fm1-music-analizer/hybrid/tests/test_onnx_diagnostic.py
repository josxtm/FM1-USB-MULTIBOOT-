import os,sys,tempfile,unittest,wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from onnx_diagnostic import diagnose
from pipeline import digest

class ONNXDiagnosticTests(unittest.TestCase):
 @unittest.skipUnless(os.environ.get('FM1_DIAG_MODEL'), 'real ONNX model opt-in')
 def test_real_silence_audit(self):
  model=os.environ['FM1_DIAG_MODEL']
  with tempfile.TemporaryDirectory() as d:
   wav=Path(d)/'silence.wav'
   with wave.open(str(wav),'wb') as w:
    w.setparams((1,2,22050,0,'NONE','not compressed'));w.writeframes(bytes(21830*2))
   report=diagnose(wav,model,digest(model),1)
   self.assertTrue(report['diagnostic_only']);self.assertTrue(report['exact_silence']);self.assertEqual(report['global_inferred_onsets']['shape'],[85,88])
   self.assertEqual(report['batches'][0]['input']['shape'],[1,43844,1])
   self.assertEqual(set(report['batches'][0]['outputs']),{'note','onset','contour'})
   self.assertEqual(report['model_sha256'],digest(model));self.assertTrue(report['providers'])

import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from benchmark_bp_opt_16e import run
class BenchmarkBpTests(unittest.TestCase):
 def test_model_digest_checked_before_inference(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'model';p.write_bytes(b'wrong')
   with self.assertRaisesRegex(ValueError,'hash del modelo'):run('missing.wav',p,'0'*64,'stock')

import hashlib,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,soundfile as sf
from resample_audit import run
class ResampleAuditTests(unittest.TestCase):
 def test_explicit_polyphase_output_and_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   source=Path(d)/'source.wav';out=Path(d)/'result.wav';a=np.zeros((480,2),dtype=np.float32);a[20:40]=[1.2,.6];sf.write(source,a,48000,subtype='FLOAT')
   report=run(source,out);data,rate=sf.read(out,dtype='float32')
   self.assertEqual((rate,len(data)),(22050,221));self.assertEqual(report['model_pcm_sha256'],hashlib.sha256(data.astype('<f4').tobytes()).hexdigest())
   self.assertEqual(report['parameters']['up'],147);self.assertEqual(report['parameters']['down'],320)
   original=out.read_bytes()
   with self.assertRaises(FileExistsError):run(source,out)
   self.assertEqual(out.read_bytes(),original)

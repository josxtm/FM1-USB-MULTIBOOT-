import hashlib,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from package_technical_candidate import build
class TechnicalCandidateTests(unittest.TestCase):
 def test_reproducibility_manifest_and_no_models(self):
  with tempfile.TemporaryDirectory() as d:
   a,b=Path(d)/'a.zip',Path(d)/'b.zip';self.assertEqual(build(a),build(b))
   with zipfile.ZipFile(a) as z:
    self.assertIsNone(z.testzip());m=json.loads(z.read('CANDIDATE-MANIFEST.json'))
    self.assertFalse(m['master_included']);self.assertFalse(m['models_included']);self.assertFalse(m['automatic_recovery_enabled'])
    self.assertEqual(set(z.namelist()),set(m['files'])|{'CANDIDATE-MANIFEST.json'})
    for name,meta in m['files'].items():
     self.assertNotIn(Path(name).suffix.lower(),{'.wav','.mid','.midi','.onnx','.safetensors','.zip'});self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),meta['sha256'])
   with self.assertRaises(FileExistsError):build(a)

import hashlib,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from package_rpi4 import build
class RaspberryPackageTests(unittest.TestCase):
 def test_no_private_assets_and_hashes(self):
  with tempfile.TemporaryDirectory() as d:
   a,b=Path(d)/'a.zip',Path(d)/'b.zip';self.assertEqual(build(a),build(b))
   with zipfile.ZipFile(a) as z:
    self.assertIsNone(z.testzip());m=json.loads(z.read('CANDIDATE-MANIFEST.json'))
    self.assertEqual(m['version'],'0.4.0-RC1');self.assertFalse(m['models_included']);self.assertFalse(m['private_master_included'])
    self.assertIn('fm1-music-analizer/hybrid/rpi4/server.py',m['files']);self.assertIn('fm1-music-analizer/hybrid/rpi4/index.html',m['files'])
    for name,entry in m['files'].items():
     self.assertNotIn(Path(name).suffix.lower(),{'.wav','.mid','.midi','.onnx','.safetensors','.zip'});self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),entry['sha256'])
   with self.assertRaises(FileExistsError):build(a)

import hashlib,json,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from package_integration_16e import build
class IntegrationPackageTests(unittest.TestCase):
 def test_rejects_unpinned_revision(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError):build('HEAD',Path(d)/'x.zip')
 @unittest.skipUnless((Path(__file__).resolve().parents[3]/'.git').exists(),'requiere checkout Git')
 def test_fixed_commit_reproducible_and_no_audio_or_models(self):
  root=Path(__file__).resolve().parents[3];commit=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
  with tempfile.TemporaryDirectory() as d:
   a,b=Path(d)/'a.zip',Path(d)/'b.zip';self.assertEqual(build(commit,a),build(commit,b))
   with zipfile.ZipFile(a) as z:
    self.assertIsNone(z.testzip());manifest=json.loads(z.read('MANIFEST.json'));self.assertEqual(manifest['source_commit'],commit);self.assertEqual(set(manifest['lots']),set('ABCDEFG'))
    for name,item in manifest['files'].items():
     self.assertNotIn(Path(name).suffix.lower(),{'.wav','.mid','.midi','.onnx','.safetensors','.zip'});self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),item['sha256'])
   with self.assertRaises(FileExistsError):build(commit,a)

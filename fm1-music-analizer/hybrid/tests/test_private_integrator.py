import json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from private_integrator import sha_file,inspect,build_synthetic_fixture
class IntegratorTests(unittest.TestCase):
    def test_fixture_keeps_original_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'synthetic.zip'; dst=Path(d)/'test-result.zip'
            with zipfile.ZipFile(src,'w') as z: z.writestr('app/index.html','fixture')
            sha=sha_file(src)
            build_synthetic_fixture(src,sha,['app/index.html'],'TEST_ONLY/component.txt',b'test',dst)
            self.assertEqual(sha_file(src),sha)
            with zipfile.ZipFile(dst) as z:
                self.assertEqual(z.read('app/index.html'),b'fixture')
                self.assertEqual(json.loads(z.read('TEST_ONLY/manifest.json'))['status'],'SYNTHETIC TEST ONLY')
            with self.assertRaises(FileExistsError): build_synthetic_fixture(src,sha,['app/index.html'],'TEST_ONLY/component.txt',b'test',dst)
    def test_wrong_hash_and_unsafe_paths(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'synthetic.zip'
            with zipfile.ZipFile(src,'w') as z: z.writestr('../escape','x')
            with self.assertRaises(ValueError): inspect(src,'0'*64,['../escape'])
            with self.assertRaises(ValueError): inspect(src,sha_file(src),['../escape'])
    def test_unknown_member(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'synthetic.zip'
            with zipfile.ZipFile(src,'w') as z: z.writestr('unexpected','x')
            with self.assertRaises(ValueError): inspect(src,sha_file(src),['expected'])

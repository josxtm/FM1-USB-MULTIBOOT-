import hashlib,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from install_offline import verify
class OfflineInstallerTests(unittest.TestCase):
 def test_hash_manifest_rejects_tamper_extras_and_traversal(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);w=p/'one.whl';w.write_bytes(b'wheel');m=p/'SHA256SUMS';m.write_text(hashlib.sha256(b'wheel').hexdigest()+'  one.whl\n');self.assertEqual(verify(p,m),1)
   w.write_bytes(b'changed')
   with self.assertRaises(ValueError):verify(p,m)
   w.write_bytes(b'wheel');(p/'extra.whl').write_bytes(b'extra')
   with self.assertRaises(ValueError):verify(p,m)
   (p/'extra.whl').unlink();m.write_text('a'*64+'  ../escape.whl\n')
   with self.assertRaises(ValueError):verify(p,m)

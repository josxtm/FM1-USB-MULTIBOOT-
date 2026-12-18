import hashlib,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'rpi4'))
from verify_wheelhouse import verify
class WheelhouseTests(unittest.TestCase):
 def test_valid_and_missing_extra_or_corrupt(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);wheel=p/'x.whl';wheel.write_bytes(b'wheel');(p/'SHA256SUMS').write_text(hashlib.sha256(b'wheel').hexdigest()+'  ./x.whl\n');self.assertEqual(verify(p),1)
   (p/'extra.whl').write_bytes(b'extra')
   with self.assertRaises(ValueError):verify(p)
   (p/'extra.whl').unlink();wheel.write_bytes(b'bad')
   with self.assertRaises(ValueError):verify(p)
 def test_traversal_and_symlink(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);h=hashlib.sha256(b'x').hexdigest();(p/'SHA256SUMS').write_text(h+'  ../x.whl\n')
   with self.assertRaises(ValueError):verify(p)
   (p/'SHA256SUMS').write_text(h+'  x.whl\n');(p/'other').write_bytes(b'x');(p/'x.whl').symlink_to(p/'other')
   with self.assertRaises(ValueError):verify(p)

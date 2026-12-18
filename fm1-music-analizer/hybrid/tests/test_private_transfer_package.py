import sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from package_private_transfer import build,FILES
class TransferPackageTests(unittest.TestCase):
 def test_reproducible_public_only_and_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   a,b=Path(d)/'a.zip',Path(d)/'b.zip'
   self.assertEqual(build(a),build(b))
   with zipfile.ZipFile(a) as z: self.assertEqual(set(z.namelist()),set(FILES)); self.assertIsNone(z.testzip())
   with self.assertRaises(FileExistsError): build(a)

import hashlib
import io
import json
import unittest
import zipfile
from package_source import FILES, archive, read_sources

SHA="a"*40
class PackageTests(unittest.TestCase):
    def setUp(self):
        self.sources={name:name.encode() for name in FILES}
    def test_reproducibility(self):
        self.assertEqual(archive(SHA,self.sources),archive(SHA,dict(reversed(list(self.sources.items())))))
    def test_manifest(self):
        with zipfile.ZipFile(io.BytesIO(archive(SHA,self.sources))) as z:
            m=json.loads(z.read("fm1-link/MANIFEST.json"))
            self.assertEqual(m["commit"],SHA)
            self.assertFalse(m["sd_image"])
            self.assertEqual(set(z.namelist()),{"fm1-link/"+name for name in (*FILES,"MANIFEST.json")})
            for name,digest in m["files"].items():
                self.assertEqual(hashlib.sha256(z.read("fm1-link/"+name)).hexdigest(),digest)
    def test_unlisted_secret_rejected(self):
        with self.assertRaises(ValueError):archive(SHA,{**self.sources,"web-token":b"secret"})
    def test_symlink_rejected(self):
        def fake(*args):
            return ("120000 blob "+"b"*40+"\t"+args[-1]+"\n").encode()
        with self.assertRaises(ValueError):read_sources(SHA,fake)
    def test_exact_commit_required(self):
        with self.assertRaises(ValueError):read_sources("HEAD")

if __name__=="__main__":unittest.main()

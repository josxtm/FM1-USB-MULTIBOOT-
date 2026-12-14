import gzip
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from e04_preflight import read, sha, verify_manifest, verify_original, verify_tree, verify_zip


def zip_fixture(entries):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for name, raw in entries:
            z.writestr(name, raw)
    return b.getvalue()


class Preflight(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.a, self.b = self.root/"a", self.root/"b"
        self.a.mkdir()
        self.b.mkdir()

    def test_equal_and_corrupt_replica(self):
        (self.a/"a.fwsc").write_bytes(b"test")
        (self.b/"a.fwsc").write_bytes(b"test")
        self.assertTrue(verify_original(self.a,self.b,"a.fwsc",(4,sha(b"test")))["byte_equal"])
        (self.b/"a.fwsc").write_bytes(b"tEst")
        with self.assertRaisesRegex(ValueError, "réplica"):
            verify_original(self.a,self.b,"a.fwsc",(4,sha(b"test")))

    def test_missing_and_truncated(self):
        (self.a/"a.fwsc").write_bytes(b"test")
        with self.assertRaisesRegex(ValueError, "falta"):
            verify_original(self.a,self.b,"a.fwsc",(4,sha(b"test")))
        (self.b/"a.fwsc").write_bytes(b"tes")
        with self.assertRaisesRegex(ValueError, "tamaño"):
            verify_original(self.a,self.b,"a.fwsc",(4,sha(b"test")))

    def test_bad_gzip_crc(self):
        raw = gzip.compress(b"test")
        broken = raw[:-8]+bytes(8)
        (self.a/"a.tar.gz").write_bytes(broken)
        (self.b/"a.tar.gz").write_bytes(broken)
        with self.assertRaises(gzip.BadGzipFile):
            verify_original(self.a,self.b,"a.tar.gz",(len(broken),sha(broken)))

    def test_zip_sum_and_crc(self):
        sums = f"{sha(b'Stock test content')}  blob\n".encode()
        raw = zip_fixture([("blob", b"Stock test content"), ("SHA256SUMS",sums)])
        self.assertEqual(verify_zip(raw)["manifest_files"],1)
        with self.assertRaisesRegex(ValueError, "CRC"):
            verify_zip(raw.replace(b"Stock test content",b"Stick test content"))
        with self.assertRaisesRegex(ValueError, "hash"):
            verify_zip(zip_fixture([("blob",b"other"),("SHA256SUMS",sums)]))

    def test_zip_json_and_incomplete_coverage(self):
        m = json.dumps({"a":{"bytes":1,"sha256":sha(b"a")}})
        entries = [("a",b"a"),("MANIFEST.json",m)]
        self.assertEqual(verify_zip(zip_fixture(entries))["members"],2)
        with self.assertRaisesRegex(ValueError, "no cubierto"):
            verify_zip(zip_fixture(entries + [("surprise",b"!")]))

    def test_paths_and_symlink(self):
        (self.b/"data").write_bytes(b"a")
        (self.a/"escape").symlink_to(self.b)
        for name in ("../b/data", "/etc/passwd", "escape/data", "a//b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                read(self.a,name)
        with self.assertRaisesRegex(ValueError,"ruta"):
            verify_zip(zip_fixture([("../a",b"a")]))

    def test_manifest_pin_and_duplicates(self):
        (self.a/"a").write_bytes(b"a")
        line = f"{sha(b'a')}  a\n".encode()
        (self.a/"SHA256SUMS").write_bytes(line)
        self.assertEqual(verify_tree(self.a,sha(line),1),{"a":sha(b"a")})
        with self.assertRaisesRegex(ValueError,"externo"):
            verify_tree(self.a,"0"*64,1)
        with self.assertRaisesRegex(ValueError,"hash/entrada"):
            verify_manifest(line*2, lambda _: b"a")

if __name__ == "__main__":
    unittest.main()

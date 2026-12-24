import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from acquire import acquire

class FakeResponse(io.BytesIO):
    def geturl(self): return "https://example.org/file"
class FakeOpener:
    def __init__(self,data): self.data=data; self.calls=0
    def open(self,request,timeout): self.calls+=1; return FakeResponse(self.data)

class TestAcquire(unittest.TestCase):
    def test_hash_and_dedup(self):
        data=b"synthetic"
        row=dict(rights_verified=True,license="fixture",sha256=hashlib.sha256(data).hexdigest(),
                 size=len(data),upstream_url="https://example.org/file")
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for x in ("01-ORIGINALS","02-QUARANTINE"): (root/x).mkdir()
            bad=FakeOpener(b"bad")
            self.assertEqual(acquire(row,root,{"example.org"},bad),"BLOCKED_HASH")
            self.assertEqual(list((root/"01-ORIGINALS").iterdir()),[])
            good=FakeOpener(data)
            self.assertEqual(acquire(row,root,{"example.org"},good),"LOCAL_VERIFIED")
            self.assertEqual(acquire(row,root,{"example.org"},good),"ALREADY_VERIFIED")
            self.assertEqual(good.calls,1)
    def test_host_gate(self):
        with tempfile.TemporaryDirectory() as d:
            row=dict(rights_verified=True,license="fixture",sha256="a"*64,size=1,
                     upstream_url="https://other.invalid/file")
            self.assertEqual(acquire(row,Path(d),{"example.org"}),"BLOCKED_METADATA")

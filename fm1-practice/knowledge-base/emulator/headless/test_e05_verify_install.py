"""Synthetic negative and positive inventory checks; no emulation."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from e05_verify_install import verify


def sha(raw): return hashlib.sha256(raw).hexdigest()


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name); self.root = self.base/'install'; self.root.mkdir()
        self.file = self.root/'lab.py'; self.file.write_bytes(b'abc')
        self.manifest = self.base/'manifest.json'
        self.doc = {'schema':'fm1.execution.install/v1','source_commit':'a'*40,
                    'files':{'lab.py':{'bytes':3,'sha256':sha(b'abc')}}}
        self.pin = self.write()

    def write(self):
        raw=json.dumps(self.doc).encode(); self.manifest.write_bytes(raw); return sha(raw)

    def test_exact(self):
        self.assertEqual(verify(self.root,self.manifest,self.pin)['verified_files'],1)
        self.assertFalse(verify(self.root,self.manifest,self.pin)['host_certified'])

    def test_modified(self):
        self.file.write_bytes(b'abd')
        with self.assertRaises(ValueError): verify(self.root,self.manifest,self.pin)

    def test_missing(self):
        self.file.unlink()
        with self.assertRaises(ValueError): verify(self.root,self.manifest,self.pin)

    def test_extra_module(self):
        (self.root/'json.py').write_bytes(b'abc')
        with self.assertRaises(ValueError): verify(self.root,self.manifest,self.pin)

    def test_bad_manifest_pin(self):
        with self.assertRaises(ValueError): verify(self.root,self.manifest,'0'*64)

    def test_traversal(self):
        self.doc['files']['../lab.py']=self.doc['files'].pop('lab.py')
        with self.assertRaises(ValueError): verify(self.root,self.manifest,self.write())

    def test_symlink(self):
        self.file.unlink(); target=self.base/'other'; target.write_bytes(b'abc'); self.file.symlink_to(target)
        with self.assertRaises(OSError): verify(self.root,self.manifest,self.pin)

    def test_duplicate_manifest_key(self):
        raw=b'{"schema":"a","schema":"b"}'; self.manifest.write_bytes(raw)
        with self.assertRaises(ValueError): verify(self.root,self.manifest,sha(raw))

if __name__ == '__main__': unittest.main()

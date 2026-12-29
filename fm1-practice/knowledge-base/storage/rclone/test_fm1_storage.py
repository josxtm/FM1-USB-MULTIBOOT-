import os
from pathlib import Path
import shutil
import tempfile
import unittest

from fm1_storage import Conflict, Missing, Rclone, Storage, Unavailable, digest, identity

class FakeTransport:
    """Local byte transport; does not use or authenticate cloud providers."""
    def __init__(self):
        self.down = []
        self.after_write_error = False
        self.writes = 0

    def copy(self, source, target, immutable=False):
        source, target = Path(source), Path(target)
        if any(str(source).startswith(p) or str(target).startswith(p) for p in self.down):
            raise Unavailable("simulated outage")
        if not source.is_file():
            raise Missing("simulated absent")
        if immutable and target.exists():
            raise Unavailable("immutable")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if immutable:
            self.writes += 1
            if self.after_write_error:
                raise Unavailable("simulated lost response")

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.root = Path(self.work.name)
        self.drive = self.root / "drive"
        self.dropbox = self.root / "dropbox"
        self.drive.mkdir()
        self.dropbox.mkdir()
        self.source = self.root / "sample.bin"
        self.source.write_bytes(b"FM1 SYNTHETIC STORAGE PROBE\x00\x01\xff")
        self.sha = digest(self.source)
        self.args = ("storage-probe", "v1", self.sha, "sample.bin")
        self.key = identity(*self.args)
        self.transport = FakeTransport()
        self.storage = Storage(self.transport, str(self.drive), str(self.dropbox))

    def test_dual_and_idempotent(self):
        result = self.storage.put(self.source, *self.args)
        self.assertEqual(result["state"], "VERIFIED_DUAL")
        self.assertEqual(self.transport.writes, 2)
        again = self.storage.put(self.source, *self.args)
        self.assertEqual(again["providers"], dict.fromkeys(("drive", "dropbox"), "VERIFIED_EXISTING"))
        self.assertEqual(self.transport.writes, 2)

    def test_read_primary(self):
        self.storage.put(self.source, *self.args)
        output = self.root / "out.bin"
        result = self.storage.get(output, *self.args)
        self.assertEqual(result["state"], "VERIFIED_PRIMARY")
        self.assertEqual(digest(output), self.sha)

    def test_fallback_write_and_read(self):
        self.transport.down.append(str(self.drive))
        self.assertEqual(self.storage.put(self.source, *self.args)["state"], "VERIFIED_FALLBACK")
        output = self.root / "out.bin"
        self.assertEqual(self.storage.get(output, *self.args)["state"], "VERIFIED_FALLBACK")
        self.assertEqual(digest(output), self.sha)

    def test_restore_primary(self):
        self.transport.down.append(str(self.drive))
        self.storage.put(self.source, *self.args)
        self.transport.down.clear()
        result = self.storage.put(self.source, *self.args)
        self.assertEqual(result["state"], "VERIFIED_DUAL")
        self.assertEqual(result["providers"]["dropbox"], "VERIFIED_EXISTING")

    def test_hash_conflict_never_overwrite_or_fallback(self):
        self.storage.put(self.source, *self.args)
        target = self.drive / self.key
        target.write_bytes(b"wrong")
        result = self.storage.put(self.source, *self.args)
        self.assertEqual(result["state"], "INTEGRITY_CONFLICT")
        self.assertFalse(result["ok"])
        self.assertEqual(target.read_bytes(), b"wrong")
        output = self.root / "out.bin"
        result = self.storage.get(output, *self.args)
        self.assertEqual(result["state"], "INTEGRITY_CONFLICT")
        self.assertFalse(output.exists())

    def test_bad_source_hash_no_write(self):
        self.source.write_bytes(b"wrong")
        with self.assertRaises(Conflict):
            self.storage.put(self.source, *self.args)
        self.assertEqual(self.transport.writes, 0)

    def test_no_overwrite_local(self):
        output = self.root / "out.bin"
        output.write_bytes(b"preserve")
        with self.assertRaises(Conflict):
            self.storage.get(output, *self.args)
        self.assertEqual(output.read_bytes(), b"preserve")

    def test_lost_write_response(self):
        self.transport.after_write_error = True
        result = self.storage.put(self.source, *self.args)
        self.assertEqual(result["state"], "VERIFIED_DUAL")
        self.assertEqual(result["providers"], dict.fromkeys(("drive", "dropbox"), "VERIFIED_AFTER_WRITE_ERROR"))

    def test_both_down(self):
        self.transport.down = [str(self.drive), str(self.dropbox)]
        self.assertFalse(self.storage.put(self.source, *self.args)["ok"])
        self.assertFalse(self.storage.get(self.root / "out.bin", *self.args)["ok"])

    def test_path_traversal(self):
        for bad in ("..", "../outside", "a/b", "a:b", "a\\b", "-flag"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                identity(bad, "v1", self.sha, "sample.bin")

    @unittest.skipUnless(shutil.which("rclone"), "real rclone not installed")
    def test_real_local_rclone_roundtrip(self):
        store = Storage(Rclone(), str(self.drive), str(self.dropbox))
        result = store.put(self.source, *self.args)
        self.assertEqual(result["state"], "VERIFIED_DUAL", result)
        output = self.root / "real.bin"
        self.assertEqual(store.get(output, *self.args)["state"], "VERIFIED_PRIMARY")
        self.assertEqual(digest(output), self.sha)
        # Re-run with primary inaccessible by removing the synthetic copy only.
        (self.drive / self.key).unlink()
        output2 = self.root / "fallback.bin"
        self.assertEqual(store.get(output2, *self.args)["state"], "VERIFIED_FALLBACK")
        self.assertEqual(digest(output2), self.sha)

if __name__ == "__main__":
    unittest.main(verbosity=2)

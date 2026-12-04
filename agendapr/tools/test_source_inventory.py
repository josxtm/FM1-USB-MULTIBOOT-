import tempfile
import unittest
from pathlib import Path
import stat
import zipfile

from source_inventory import inspect_source, sha256


class InventoryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def archive(self, entries):
        path = self.root / "source.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for name, value in entries:
                archive.writestr(name, value)
        return path

    def test_inventory_preserves_original_and_does_not_certify_parity(self):
        path = self.archive([("index.html", "<html>fixture</html>"), ("assets/a.svg", "<svg/>")])
        original = path.read_bytes()
        manifest = inspect_source(path, expected_sha256=sha256(original))
        self.assertEqual(original, path.read_bytes())
        self.assertEqual(manifest["entry"], "index.html")
        self.assertEqual(len(manifest["files"]), 2)
        self.assertTrue(manifest["expected_digest_matched"])
        self.assertEqual(manifest["provenance"], "not_verified")
        self.assertFalse(manifest["apk_ready"])
        self.assertEqual(list(self.root.iterdir()), [path])

    def test_single_html(self):
        path = self.root / "agenda.html"
        path.write_text("<html>fixture</html>")
        self.assertEqual(inspect_source(path)["entry"], "agenda.html")

    def test_wrong_digest(self):
        path = self.archive([("index.html", "<html/>")])
        with self.assertRaises(ValueError):
            inspect_source(path, expected_sha256="0" * 64)

    def test_unsafe_members(self):
        for name in ("../escape.html", "/absolute.html", "a\\evil", "C:/bad", "a/../bad"):
            with self.subTest(name=name):
                path = self.archive([("index.html", "<html/>"), (name, "bad")])
                with self.assertRaises(ValueError):
                    inspect_source(path)

    def test_case_collision(self):
        path = self.archive([("index.html", "<html/>"), ("INDEX.HTML", "other")])
        with self.assertRaises(ValueError):
            inspect_source(path)

    def test_symlink(self):
        link = zipfile.ZipInfo("link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        path = self.archive([("index.html", "<html/>"), (link, "../outside")])
        with self.assertRaises(ValueError):
            inspect_source(path)

    def test_entry_required_for_ambiguous_export(self):
        path = self.archive([("a/index.html", "a"), ("b/index.html", "b")])
        with self.assertRaises(ValueError):
            inspect_source(path)
        self.assertEqual(inspect_source(path, entry="b/index.html")["entry"], "b/index.html")

    def test_empty_entry_rejected(self):
        with self.assertRaises(ValueError):
            inspect_source(self.archive([("index.html", "")]))


if __name__ == "__main__":
    unittest.main()

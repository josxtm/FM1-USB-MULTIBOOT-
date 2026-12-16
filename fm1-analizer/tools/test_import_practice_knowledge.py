"""Regression tests for the routed documentary importer; no hardware access."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from import_practice_knowledge import project, sync_index


def fixture():
    common = dict(module="connectivity.wifi", targets=["analyzer"],
                  verification_status="hypothesis",
                  evidence=[{"kind": "source_code", "reference": "https://example.org/source"}],
                  dependencies=[{"module": "firmware.catalogue", "kind": "research"}],
                  integration_status={"analyzer": "pending"},
                  batch="synthetic.json", date="2026-11-29", quality="research")
    return dict(schema=1, contract_version=2, app="analyzer", batches=[], conflicts=[],
                tutorials=[dict(common, firmware="Synthetic", ver="1", typ="documentation",
                                src="https://example.org/manual", goal="test")],
                catalogue=[dict(common, name="Synthetic", version="1", status="pending",
                                url="https://example.org/catalogue")],
                extra_leads=[dict(common, name="Synthetic lead", status="pending",
                                  url="https://example.org/lead")])


def run(data):
    return project(json.dumps(data).encode())


class ImportContractTests(unittest.TestCase):
    def test_all_sections_and_safety(self):
        data = fixture()
        result = run(data)
        self.assertEqual([r["kind"] for r in result["entries"]], ["tutorial", "catalogue", "lead"])
        self.assertFalse(result["allowsTx"])
        for row in result["entries"]:
            self.assertFalse(row["allowsTx"])
            self.assertFalse(row["physicalVerified"])
            self.assertEqual(row["dependencies"], data["tutorials"][0]["dependencies"])
            self.assertEqual(row["evidence"], data["tutorials"][0]["evidence"])

    def test_documentary_claims_cannot_grant_operational_authority(self):
        data = fixture()
        data["allowsTx"] = True
        for section in ("tutorials", "catalogue", "extra_leads"):
            for item in data[section]:
                item.update(allowsTx=True, physicalVerified=True,
                            verification_status="confirmed",
                            targets=["practice", "analyzer"],
                            integration_status={"analyzer": "integrated"})
        result = run(data)
        self.assertFalse(result["allowsTx"])
        for row in result["entries"]:
            self.assertFalse(row["allowsTx"])
            self.assertFalse(row["physicalVerified"])
            self.assertEqual(row["targets"], ["practice", "analyzer"])
            self.assertEqual(row["verificationStatus"], "confirmed")

    def test_wrong_index(self):
        for app in ("practice", "all", None):
            with self.subTest(app=app), self.assertRaises(ValueError):
                run(dict(fixture(), app=app))

    def test_conflicts(self):
        with self.assertRaises(ValueError):
            run(dict(fixture(), conflicts=[{"synthetic": True}]))

    def test_routing(self):
        for targets in ([], ["practice"], ["screen"], ["analyzer", "unknown"]):
            data = fixture()
            data["tutorials"][0]["targets"] = targets
            with self.subTest(targets=targets), self.assertRaises(ValueError):
                run(data)
        data = fixture()
        data["tutorials"][0]["targets"] = ["shared"]
        self.assertEqual(len(run(data)["entries"]), 3)

    def test_empty_index(self):
        data = dict(fixture(), tutorials=[], catalogue=[], extra_leads=[])
        self.assertEqual(run(data)["entries"], [])

    def test_invalid_url(self):
        data = fixture()
        data["extra_leads"][0]["url"] = "file:///tmp/test"
        with self.assertRaises(ValueError):
            run(data)


class IncrementalImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.index = root / "analyzer-index.json"
        self.output = root / "documentary.json"
        self.manifest = root / "index-fingerprints.json"
        self.index.write_text(json.dumps(fixture()), encoding="utf-8")

    def test_exact_repeat_does_not_replace(self):
        _, changed = sync_index(self.index, self.output)
        self.assertTrue(changed)
        before = self.output.stat().st_mtime_ns
        with patch("import_practice_knowledge.os.replace") as replace:
            _, changed = sync_index(self.index, self.output)
            replace.assert_not_called()
        self.assertFalse(changed)
        self.assertEqual(self.output.stat().st_mtime_ns, before)

    def test_invalid_input_preserves_previous(self):
        sync_index(self.index, self.output)
        before = self.output.read_bytes()
        self.index.write_text(json.dumps(dict(fixture(), conflicts=[{}])))
        with self.assertRaises(ValueError):
            sync_index(self.index, self.output)
        self.assertEqual(self.output.read_bytes(), before)

    def test_changed_or_tampered_output_is_repaired(self):
        sync_index(self.index, self.output)
        self.output.write_text("{}")
        result, changed = sync_index(self.index, self.output)
        self.assertTrue(changed)
        self.assertEqual(json.loads(self.output.read_bytes()), result)

    def test_manifest_validation(self):
        raw = self.index.read_bytes()
        canonical = json.dumps(json.loads(raw), ensure_ascii=False, sort_keys=True,
                               separators=(",", ":"), allow_nan=False).encode("utf-8")
        entry = dict(app="analyzer", bytes_sha256=hashlib.sha256(raw).hexdigest(),
                     canonical_sha256=hashlib.sha256(canonical).hexdigest(), size_bytes=len(raw))
        manifest = {"schema": 1, "source_commit": "fixture",
                    "indexes": {"analyzer-index.json": entry}}
        self.manifest.write_text(json.dumps(manifest))
        sync_index(self.index, self.output, self.manifest)
        previous = self.output.read_bytes()
        entry["bytes_sha256"] = "0" * 64
        self.manifest.write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            sync_index(self.index, self.output, self.manifest)
        self.assertEqual(self.output.read_bytes(), previous)

    def test_failed_replace_preserves_previous_and_removes_temp(self):
        sync_index(self.index, self.output)
        before = self.output.read_bytes()
        self.index.write_text(json.dumps(fixture(), indent=2))
        with patch("import_practice_knowledge.os.replace", side_effect=OSError("test")):
            with self.assertRaises(OSError):
                sync_index(self.index, self.output)
        self.assertEqual(self.output.read_bytes(), before)
        self.assertEqual(list(self.output.parent.glob(".documentary-*")), [])


if __name__ == "__main__":
    unittest.main()

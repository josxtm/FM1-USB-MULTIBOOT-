import json
import tempfile
import unittest
from pathlib import Path

from cho.index_fingerprints import compare_indexes, fingerprint, publish_manifest


def index(app="practice", tutorials=None, conflicts=None, batches=None):
    return {"schema": 1, "app": app, "contract_version": 2,
            "tutorials": tutorials or [], "catalogue": [], "extra_leads": [],
            "conflicts": conflicts or [], "batches": batches or []}


def manifest(data, source="a"):
    raw = json.dumps(data).encode()
    return {"schema": 1, "source_commit": source,
            "indexes": {"practice-index.json": fingerprint(data, raw)}}


class IndexFingerprintTests(unittest.TestCase):
    def test_formatting_does_not_change_canonical_hash(self):
        data = index()
        first = fingerprint(data, json.dumps(data).encode())
        second = fingerprint(data, json.dumps(data, sort_keys=True, indent=2).encode())
        self.assertNotEqual(first["bytes_sha256"], second["bytes_sha256"])
        self.assertEqual(first["canonical_sha256"], second["canonical_sha256"])

    def test_content_changes(self):
        report = compare_indexes(manifest(index(tutorials=[{"goal": "new"}])), manifest(index()))
        row = report["indexes"]["practice-index.json"]
        self.assertEqual(row["state"], "changed")
        self.assertEqual(row["changed_sections"], ["tutorials"])

    def test_conflict_and_metadata_changes_cannot_be_ignored(self):
        before = manifest(index())
        for data in (index(conflicts=[{"kind": "tutorial"}]), index(batches=[{"batch": "new"}])):
            report = compare_indexes(manifest(data), before)
            row = report["indexes"]["practice-index.json"]
            self.assertEqual(row["state"], "changed")
            self.assertTrue(row["changed_sections"] or row["metadata_changed"])

    def test_manifest_writes_expected_indexes_without_modifying_input(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            names = ["all-index.json", "knowledge-index.json", "practice-index.json", "analyzer-index.json"]
            for name in names:
                (out / name).write_text(json.dumps(index()))
            before = {name: (out / name).read_bytes() for name in names}
            result = publish_manifest(out, ["practice", "analyzer"], "commit")
            self.assertEqual(set(result["indexes"]), set(names))
            self.assertEqual(json.loads((out / "index-fingerprints.json").read_text()), result)
            self.assertEqual(before, {name: (out / name).read_bytes() for name in names})

    def test_added_removed_and_unchanged(self):
        before = manifest(index())
        after = manifest(index(), "b")
        after["indexes"]["other"] = after["indexes"].pop("practice-index.json")
        result = compare_indexes(after, before)["indexes"]
        self.assertEqual(result["other"]["state"], "added")
        self.assertEqual(result["practice-index.json"]["state"], "removed")
        self.assertEqual(compare_indexes(before, before)["indexes"]["practice-index.json"]["state"], "unchanged")

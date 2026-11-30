import copy
import unittest

from cho.source_inventory import inventory, lookup


def fixture():
    row = {"firmware": "SQ-80", "ver": "v0.14.0", "goal": "Review",
           "src": "https://example.org/manual?version=1", "module": "firmware.tutorials",
           "batch": "b.json", "date": "2026-11-30", "targets": ["practice"],
           "verification_status": "confirmed",
           "evidence": [{"kind": "documentation", "reference": "https://example.org/manual?version=1"},
                        {"kind": "source_code", "reference": "https://example.org/repo"}]}
    return {"tutorials": [row], "catalogue": [], "extra_leads": []}


class RadarSourceInventoryTests(unittest.TestCase):
    def test_exact_url_and_evidence_roles(self):
        report = inventory(fixture(), "commit")
        self.assertEqual(report["source_count"], 2)
        match = lookup(report, url="https://example.org/manual?version=1")
        self.assertEqual(match["matches"][0]["records"][0]["reference_kinds"],
                         ["documentation", "primary"])
        self.assertEqual(lookup(report, url="https://example.org/manual")["matches"], [])

    def test_name_and_version_preserved(self):
        data = fixture()
        second = copy.deepcopy(data["tutorials"][0])
        second.update(ver="experimental", batch="c.json")
        data["tutorials"].append(second)
        matches = lookup(inventory(data, "commit"), name=" sq-80 ")["matches"]
        self.assertEqual({row["version"] for row in matches[0]["records"]}, {"v0.14.0", "experimental"})

    def test_no_remote_claim_or_nonpublic_reference(self):
        data = fixture()
        data["tutorials"][0]["evidence"].extend([
            {"kind": "source_code", "reference": "file:///private"},
            {"kind": "documentation", "reference": "https://user:pass@example.org"},
            {"kind": "software_test", "reference": "abcd"}])
        report = inventory(data, "commit")
        self.assertEqual(report["source_count"], 2)
        self.assertIn("not remote page hashes", report["scope"])

    def test_deterministic_without_mutation(self):
        data = fixture()
        original = copy.deepcopy(data)
        before = inventory(data, "commit")
        data["tutorials"].append(copy.deepcopy(data["tutorials"][0]))
        self.assertEqual(before, inventory(data, "commit"))
        self.assertEqual(data["tutorials"][0], original["tutorials"][0])

    def test_changed_evidence_changes_fingerprint(self):
        data = fixture()
        before = inventory(data, "commit")
        data["tutorials"][0]["goal"] = "New goal"
        after = inventory(data, "commit")
        self.assertNotEqual(before["sources"][0]["records_sha256"], after["sources"][0]["records_sha256"])

    def test_missing_query_fails(self):
        with self.assertRaises(ValueError):
            lookup(inventory(fixture(), "commit"))

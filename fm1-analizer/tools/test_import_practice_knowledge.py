"""Regression tests for the routed documentary importer; no hardware access."""
import json
import unittest
from import_practice_knowledge import project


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


if __name__ == "__main__":
    unittest.main()

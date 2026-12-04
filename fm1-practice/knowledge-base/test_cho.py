"""Acceptance tests for CHO, including pinned Git references."""
import copy
import hashlib
import json
import os
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path

import build
import sync_audit
from cho import coordinator, registry
from cho.deduplicator import consolidate, source_candidates
from cho.dependencies import audit_dependencies
from cho.router import SECTIONS, app_index
from cho.validator import check_record
from integrate_unico import integrate
import test_pipeline


ANALYZER = "ea45b8131301d37c89310a0f86f3de2675c705f2"
BASE = "7dfa109ad9446af8f14e6da3583350f9d9947615"


class ChoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = registry.load_registry()
        cls.paths = sorted((registry.ROOT / "batches").glob("*.json"))
        cls.data = build.compile_batches(cls.paths)

    def test_at01_historical_batches(self):
        self.assertGreaterEqual(len(self.data["batches"]), 5)
        for path in self.paths:
            batch = build.load(path)
            self.assertIsInstance(batch["limitations"], str)
            self.assertIsInstance(batch["tutorials"], dict)
            self.assertIsInstance(batch["catalogue"], list)
            self.assertIsInstance(batch["extra_leads"], list)

    def test_at02_shared(self):
        data = {**{key: [] for key in SECTIONS}, "extra_leads": [
            {"module": "documentation.leads", "targets": ["shared"]}]}
        for app, count in (("practice", 1), ("analyzer", 1), ("screen", 0)):
            self.assertEqual(len(app_index(data, app)["extra_leads"]), count)

    def test_at03_dynamic_project(self):
        projects, modules = copy.deepcopy(self.registry)
        projects["projects"]["new-project"] = {"index": True, "kind": "project", "capabilities": []}
        targets = set(registry.index_targets(projects))
        self.assertIn("new-project", targets)
        row = {"targets": ["new-project"], "module": "documentation.leads"}
        check_record(row, None, "fixture", targets, modules["modules"])
        data = {**{section: [] for section in SECTIONS}, "extra_leads": [row]}
        self.assertEqual(app_index(data, "new-project")["extra_leads"], [row])
        row["targets"].append("analyzer")
        self.assertEqual(app_index(data, "analyzer")["extra_leads"][0]["targets"], ["analyzer"])

    def check(self, row):
        return build.check_module_targets(row, "firmware.tutorials", "fixture", self.registry)

    def test_at04_unknown_destination(self):
        for target in ("unknown", "screen", {}):
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.check({"targets": [target]})

    def test_at05_cycles_and_missing(self):
        config = {"modules": {
            "a": {"dependencies": ["b", "absent"]}, "b": {"dependencies": ["a"]},
            "c": {"dependencies": ["a"]},
        }}
        report = audit_dependencies(config, {section: [] for section in SECTIONS})
        self.assertEqual(report["cycle_modules"], ["a", "b"])
        self.assertEqual(report["missing"][0]["module"], "absent")
        self.assertEqual(report["blocked_modules"], ["a", "b", "c"])

    def test_at06_optional(self):
        config = {"modules": {"a": {"dependencies": [
            {"kind": "optional", "module": "b"}]}, "b": {"dependencies": []}}}
        report = audit_dependencies(config, {section: [] for section in SECTIONS})
        self.assertEqual(report["blocked_modules"], [])

    def test_at07_bad_evidence(self):
        for evidence in ([], [{"kind": {}, "reference": "x"}], [{"kind": "manual"}]):
            row = {"verification_status": "confirmed", "evidence": evidence}
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.check(row)

    def test_at08_confirmed_without_evidence(self):
        with self.assertRaisesRegex(ValueError, "confirmed"):
            self.check({"verification_status": "confirmed"})

    def test_at09_physical_classification(self):
        for kind in ("physical_test", "physical_own", "physical_external"):
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                self.check({"evidence": [{"kind": kind, "reference": "https://example.org"}]})

    def variant(self, batch, targets, value="same"):
        return {"batch": batch, "quality": "research", "date": "2026-11-29",
                "targets": targets, "integration_status": {}, "module": "connectivity.wifi",
                "name": "fixture", "value": value, "evidence": [{"kind": "manual", "reference": value}]}

    def test_at10_exact_duplicates(self):
        duplicates = []
        rows = consolidate({("fixture",): [self.variant("a", ["practice"]),
                                          self.variant("b", ["analyzer"])]}, [], duplicates, "lead")
        self.assertEqual(rows[0]["targets"], ["analyzer", "practice"])
        self.assertEqual(duplicates[0]["kind"], "exact")

    def test_at11_partial_overlap(self):
        rows = [self.variant("a", ["practice"]), self.variant("b", ["analyzer"])]
        rows[1]["name"] = "independent"
        candidates = source_candidates(rows)
        self.assertEqual([row["kind"] for row in candidates], ["shared_source"])

    def conflict(self):
        rows = [self.variant("a", ["practice"]), self.variant("b", ["analyzer"], "different"),
                self.variant("c", ["shared"], "different"), self.variant("d", ["analyzer"], "different")]
        conflicts = []
        selected = consolidate({("fixture",): rows}, conflicts, [], "lead")
        return selected[0], conflicts

    def test_at12_conflict_retains_evidence(self):
        _, conflicts = self.conflict()
        self.assertEqual(conflicts[0]["fields"], ["evidence", "value"])
        self.assertEqual(conflicts[0]["rejected_record"]["evidence"][0]["reference"], "same")

    def test_at13_conflict_does_not_expand(self):
        selected, _ = self.conflict()
        self.assertEqual(selected["targets"], ["analyzer"])

    def test_at14_missing_legacy_route(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.json"
            for batch, section in (("missing.json", "tutorials"),
                                   ("2026-11-29-prioridades-v0.4.0.json", "extra_leads")):
                path.write_text(json.dumps({"schema": 1, "routes": [{
                    "batch": batch, "section": section, "rationale": "fixture", "targets": ["practice"]}]}))
                with self.subTest(batch=batch, section=section), self.assertRaisesRegex(ValueError, "sin registros"):
                    build.compile_batches(self.paths, routing_path=path)

    def test_at15_persistent_coordination(self):
        _, _, _, _, _, report, state = sync_audit.build_inputs()
        requests = [row for row in report["requests"]
                    if row["origin_project"] == "screen"
                    and row["destination_project"] == "analyzer"
                    and row["module"] == "connectivity.wifi"]
        self.assertTrue(requests, "Missing SCREEN/ANALYZER Wi-Fi coordination")
        for request in requests:
            expected = [row["response_id"] for row in report["responses"]
                        if row["request_id"] == request["request_id"]]
            self.assertEqual(sorted(request["response_ids"]), sorted(expected))
        self.assertTrue(any(row["response_ids"] for row in requests))
        self.assertTrue(any(event["kind"] == "documented"
                            for event in state["projects"]["wifi"]))

    def test_at16_invalid_transition(self):
        with self.assertRaisesRegex(ValueError, "Transición inválida"):
            coordinator.request_history({"status": "closed", "created_at": "2026-11-29T00:00:00Z",
                                         "transitions": [{"status": "closed", "at": "2026-11-29T01:00:00Z"}]})

    def test_at17_duplicate_events(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "integrations").mkdir()
            original = next((registry.ROOT / "coordination/integrations").glob("*.json"))
            row = registry.read_json(original)
            for identifier in ("first", "second"):
                (root / "integrations" / f"{identifier}.json").write_text(
                    json.dumps({**row, "event_id": identifier}))
            with self.assertRaisesRegex(ValueError, "duplicado"):
                coordinator.audit_coordination(root, self.registry[0]["projects"],
                                               self.registry[1]["modules"], {})

    def test_at18_reproducible_indexes(self):
        self.assertEqual(build.compile_batches(reversed(self.paths)), self.data)

    def test_at19_existing_consumer(self):
        tracked = subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", BASE, "--", "fm1-practice/knowledge-base/batches"],
            cwd=registry.ROOT.parents[1], text=True).splitlines()
        historical = [registry.ROOT / "batches" / Path(path).name for path in tracked]
        data = build.compile_batches(historical)
        for label, index, expected in (
            ("all", data, "9e1a8294b6f673fd8ae31ea673d40dfb0ace4f0c3ab26509f22aa9860e3629c2"),
            ("practice", app_index(data, "practice"), "3c09e7d6b3e94c434a87b22521583d89fdb35c47ba3b2dc97a2317e4a7d5c354"),
            ("analyzer", app_index(data, "analyzer"), "6db01c09e1e4b34ca89f20a15912ae638acd6facba8d613fc39ab9cfd4a67db9"),
        ):
            normalized = {key: value for key, value in index.items() if key != "conflicts"}
            with self.subTest(index=label):
                digest = hashlib.sha256(json.dumps(normalized, sort_keys=True, ensure_ascii=False).encode())
                self.assertEqual(digest.hexdigest(), expected)
        master, _, _, _ = test_pipeline.PipelineTests().fixture()
        _, report = integrate(master, app_index(data, "practice"), "2.0.0")
        self.assertEqual(report["tutorials"], 45)

    def test_at20_real_wifi_batch(self):
        name, source = next(iter(self.registry[0]["external_batches"].items()))
        content = subprocess.check_output(
            ["git", "show", f"{source['commit']}:fm1-practice/knowledge-base/batches/{name}"])
        self.assertEqual(hashlib.sha256(content).hexdigest(), source["sha256"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / name
            path.write_bytes(content)
            historical = [item for item in self.paths if item.name != name]
            data = build.compile_batches([*historical, path])
        result = app_index(data, "analyzer")
        # Scope the pinned Wi-Fi regression to its own module. New analyzer
        # research must not invalidate the historical count of Wi-Fi records.
        wifi_result = {**result, **{key: [row for row in result[key]
                       if row["module"] == "connectivity.wifi"] for key in SECTIONS}}
        self.assertEqual(sum(len(wifi_result[key]) for key in SECTIONS), 10)
        with tempfile.TemporaryDirectory() as directory:
            importer = Path(directory) / "consumer.py"
            importer.write_bytes(subprocess.check_output([
                "git", "show", f"{ANALYZER}:fm1-analizer/tools/import_practice_knowledge.py"]))
            imported = runpy.run_path(str(importer))["project"](json.dumps(result).encode())
        self.assertEqual(len(imported["entries"]), sum(len(result[key]) for key in SECTIONS))
        self.assertEqual(sum(row["module"] == "connectivity.wifi" for row in imported["entries"]), 10)
        self.assertFalse(imported["allowsTx"])
        self.assertTrue(all(not row["physicalVerified"] for row in imported["entries"]))
        for key in SECTIONS:
            self.assertFalse(any(row["module"] == "connectivity.wifi"
                                 for row in app_index(data, "practice")[key]))

    def test_at21_inventory(self):
        projects, _ = self.registry
        data = registry.git_json(projects["main_commit"], "PROJECTS.json")
        inventory = registry.validate_inventory(projects, data)
        refs = "0 refs/heads/fm1-wifi-connectivity-20261129\n"
        result = registry.audit_branches(inventory, refs)
        if inventory["wifi"]["branch"] is None:
            self.assertIn("fm1-wifi-connectivity-20261129", result["unassigned_branch_candidates"]["wifi"])
        with self.assertRaisesRegex(ValueError, "ausentes"):
            registry.validate_inventory({**projects, "projects": {"invented-project": {}}}, data)

    def test_at22_artifact_integrity(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            subprocess.run(["python3", str(registry.ROOT / "build.py"), "--out", directory,
                            "--version", "test"], check=True, capture_output=True)
            targets = registry.index_targets(self.registry[0])
            sync_audit.verify_zip(out, "test", targets)
            (out / "knowledge-index.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "bytes distintos"):
                sync_audit.verify_zip(out, "test", targets)

    def test_at23_product_scope(self):
        # Check this change against its actual target; historical batch hashes are tested in AT19.
        base = os.environ.get("SCOPE_BASE") or "HEAD"
        if not base.strip("0"):
            base = "HEAD"
        diff = subprocess.check_output(
            ["git", "diff", "--no-renames", "--name-status", base],
            cwd=registry.ROOT.parents[1], text=True).splitlines()
        prefix = "fm1-practice/knowledge-base/"
        for entry in diff:
            status, path = entry.split("\t", 1)
            self.assertTrue(path == ".github/workflows/fm1-practice-knowledge.yml" or path.startswith(prefix), path)
            if status != "A" and path.startswith(prefix + "batches/"):
                self.assertIn(Path(path).name, self.registry[0]["external_batches"])

    def test_at24_controlled_bad_records(self):
        for row in ({"verification_status": []}, {"integration_status": {"practice": []}},
                    {"dependencies": [{"module": [], "kind": "required"}]}):
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.check(row)


if __name__ == "__main__":
    unittest.main()

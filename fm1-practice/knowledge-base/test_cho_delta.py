import copy
import json
import tempfile
import unittest
from pathlib import Path

from cho.delta import compare, publish_delta


def row(key, kind="conflict", evidence=None):
    return {"finding_id": key, "kind": kind, "module": "firmware.catalogue",
            "evidence": evidence or [], "candidate_requests": ["b", "a"]}


def handoff(*rows, commit="abc"):
    return {"schema": 1, "producer": "CHOA", "consumer": "CHOCOR",
            "source_commit": commit, "findings": list(rows)}


class FindingDeltaTests(unittest.TestCase):
    def test_initial_inventory_not_false_new(self):
        result = compare(handoff(row("a"), row("b")))
        self.assertEqual(result["mode"], "initial_inventory")
        self.assertEqual(result["counts"]["initial"], 2)
        self.assertEqual(result["counts"]["new"], 0)

    def test_comparison_and_priority(self):
        previous = handoff(row("a"), row("b"), row("c"), commit="old")
        current = handoff(row("a"), row("b", evidence=[{"source": "new"}]),
                          row("d", "dependency_blocked"), commit="new")
        result = compare(current, previous)
        self.assertEqual(result["counts"], {"initial": 0, "new": 1, "changed": 1,
                                             "unchanged": 1, "not_observed": 1})
        self.assertEqual(result["baseline_commit"], "old")
        self.assertEqual(result["findings"][3]["triage"], "high")

    def test_order_only_is_unchanged(self):
        before = handoff(row("a", evidence=[{"x": 1}, {"x": 2}]))
        after = copy.deepcopy(before)
        after["findings"][0]["evidence"].reverse()
        after["findings"][0]["candidate_requests"].reverse()
        self.assertEqual(compare(after, before)["counts"]["unchanged"], 1)

    def test_assignment_change_detected(self):
        before = handoff(row("a"))
        after = copy.deepcopy(before)
        after["findings"][0]["tracked_by"] = "task-1"
        self.assertEqual(compare(after, before)["counts"]["changed"], 1)

    def test_invalid_baseline_and_duplicate_fail(self):
        with self.assertRaises(ValueError):
            compare(handoff(row("a")), {})
        with self.assertRaises(ValueError):
            compare(handoff(row("a"), row("a")))

    def test_publish_is_reproducible_and_preserves_input(self):
        current = handoff(row("a"))
        original = copy.deepcopy(current)
        with tempfile.TemporaryDirectory() as path:
            out = Path(path)
            report = publish_delta(out, current)
            self.assertEqual(json.loads((out / "choa-findings-delta.json").read_text()), report)
            first = (out / "choa-findings-delta.json").read_bytes()
            publish_delta(out, current)
            self.assertEqual((out / "choa-findings-delta.json").read_bytes(), first)
        self.assertEqual(current, original)

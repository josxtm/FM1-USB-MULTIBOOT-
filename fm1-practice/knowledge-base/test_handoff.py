import unittest

from cho.handoff import build_handoff


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.audit = {"source_commit": "first", "unassigned_records": [
            {"module": "connectivity.wifi", "kind": "extra_leads", "name": "Example", "batch": "example.json"}]}
        self.dependencies = {"blocked_modules": [], "edges": []}
        self.request = {"request_id": "screen-wifi", "destination_project": "analyzer",
                        "module": "connectivity.wifi", "status": "pending"}
        self.coordination = {"requests": [self.request], "tasks": []}

    def report(self):
        return build_handoff(self.audit, [], self.dependencies, self.coordination)

    def test_stable_proposal_and_tracking(self):
        proposal, = self.report()["task_proposals"]
        self.audit["source_commit"] = "second"
        self.assertEqual(self.report()["task_proposals"], [proposal])
        self.coordination["tasks"].append(proposal)
        self.assertEqual(self.report()["task_proposals"], [])
        self.assertEqual(self.report()["findings"][0]["tracked_by"], proposal["task_id"])
        self.audit["unassigned_records"].clear()
        self.assertFalse(self.report()["tracked_findings"][0]["observed"])

    def test_ambiguous_request_stays_for_review(self):
        self.coordination["requests"].append({**self.request, "request_id": "also-wifi"})
        report = self.report()
        self.assertEqual(report["task_proposals"], [])
        self.assertEqual(report["findings"][0]["candidate_requests"], ["also-wifi", "screen-wifi"])

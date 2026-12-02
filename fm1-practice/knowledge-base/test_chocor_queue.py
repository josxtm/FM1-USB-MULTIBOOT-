import tempfile
import unittest
from pathlib import Path

from cho.task_queue import build_queue, publish_queue


def request(key="r", priority="normal", status="accepted", deps=None):
    return {"request_id": key, "destination_project": "practice", "priority": priority,
            "status": status, "blocked_by": deps or [], "module": "firmware.catalogue",
            "acceptance_criteria": ["verified evidence"]}


def task(key="t", request_id="r", project="practice", status="pending", finding=None):
    return {"task_id": key, "request_id": request_id, "project": project,
            "status": status, "objective": "review", "finding_id": finding}


def queue(reqs, tasks, findings=(), proposals=()):
    return build_queue({"requests": reqs, "tasks": tasks},
                       {"source_commit": "abc", "findings": list(findings),
                        "task_proposals": list(proposals)})


class ChocorQueueTests(unittest.TestCase):
    def test_priority_and_stable_order(self):
        report = queue([request("a", "low"), request("b", "urgent")],
                       [task("z", "b"), task("c", "a"), task("a", "b")])
        self.assertEqual([x["task_id"] for x in report["tasks"]], ["a", "z", "c"])
        self.assertEqual(report["counts"]["candidate_for_review"], 3)

    def test_dependency_blocks(self):
        report = queue([request(deps=["d"])], [task()])
        self.assertEqual(report["tasks"][0]["state"], "waiting_dependencies")

    def test_owner_mismatch(self):
        self.assertEqual(queue([request()], [task(project="analyzer")])["tasks"][0]["state"],
                         "owner_review")

    def test_terminal_and_inactive(self):
        report = queue([request(status="closed")], [task("a", status="done"), task("b")])
        self.assertEqual([x["state"] for x in report["tasks"]], ["terminal", "inactive_request"])

    def test_blocked_task_or_request(self):
        for req, work in [(request(status="blocked"), task()), (request(), task(status="blocked"))]:
            self.assertEqual(queue([req], [work])["tasks"][0]["state"], "blocked")

    def test_missing_finding_not_automatically_resolved(self):
        report = queue([request()], [task(finding="f")], proposals=[{"task_id": "p"}])
        self.assertEqual(report["tasks"][0]["state"], "finding_not_observed")
        self.assertEqual(report["unaccepted_proposals"], ["p"])

    def test_publish_deterministic(self):
        coordination = {"requests": [request()], "tasks": [task()]}
        handoff = {"source_commit": "abc", "findings": [], "task_proposals": []}
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            publish_queue(out, coordination, handoff)
            first = (out / "chocor-task-queue.json").read_bytes()
            publish_queue(out, coordination, handoff)
            self.assertEqual(first, (out / "chocor-task-queue.json").read_bytes())


class ReconciledQueueTests(unittest.TestCase):
    def setUp(self):
        self.queue = queue([request()], [task("a", finding="f"), task("z")], findings=[{"finding_id": "f"}])
        self.entry = {"task_id": "a", "request_id": "r", "finding_id": "f", "owner": "practice",
                      "task_status": "pending", "order_id": "AR-TASK-f", "action": "review_task_closure"}
        self.observed = {"handoff": {"source_commit": "abc"}, "dashboard_commit": "def",
                         "chocor_reconciliation": {"tasks": [self.entry]}}

    def test_move_reviewed_effect_out_of_new_work_queue(self):
        from cho.task_queue import reconcile_queue
        report = reconcile_queue(self.queue, self.observed)
        self.assertEqual(self.queue["next_review_by_project"], {"practice": "a"})
        self.assertEqual(report["next_review_by_project"], {"practice": "z"})
        self.assertEqual(report["counts"]["review_task_closure"], 1)
        self.assertEqual(report["tasks"][0]["task_status"], "pending")
        self.assertEqual(report["observation_commit"], "def")
        self.assertEqual(reconcile_queue(report, self.observed), report)

    def test_wrong_audit_commit_rejected(self):
        from cho.task_queue import reconcile_queue
        self.observed["handoff"]["source_commit"] = "other"
        with self.assertRaises(ValueError):
            reconcile_queue(self.queue, self.observed)

    def test_other_owner_and_blocked_task_unchanged(self):
        from cho.task_queue import reconcile_queue
        self.entry["owner"] = "screen"
        self.assertEqual(reconcile_queue(self.queue, self.observed)["tasks"], self.queue["tasks"])
        self.entry["owner"] = "practice"
        self.queue["tasks"][0]["state"] = "waiting_dependencies"
        self.assertEqual(reconcile_queue(self.queue, self.observed)["tasks"], self.queue["tasks"])

    def test_multiple_orders_require_assessment_not_redispatch(self):
        from cho.task_queue import reconcile_queue
        self.observed["chocor_reconciliation"]["tasks"].append({**self.entry, "order_id": "AR-TASK-other"})
        self.assertEqual(reconcile_queue(self.queue, self.observed)["counts"]["review_multiple_effects"], 1)

    def test_new_snapshot_does_not_inherit_stale_evidence(self):
        from cho.task_queue import reconcile_queue
        report = reconcile_queue(self.queue, self.observed)
        self.observed["dashboard_commit"] = "new"
        self.observed["chocor_reconciliation"]["tasks"] = []
        fresh = reconcile_queue(report, self.observed)
        self.assertEqual(fresh["tasks"], self.queue["tasks"])
        self.assertEqual(fresh["observation_commit"], "new")

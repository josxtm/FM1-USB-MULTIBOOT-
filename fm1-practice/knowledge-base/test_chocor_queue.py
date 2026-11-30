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

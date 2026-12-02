import copy
import unittest

from auto_resolved import chocor_reconciliation


class ChocorReconciliationTests(unittest.TestCase):
    def setUp(self):
        effect = {"reference": "a" * 40, "result_blob": "b" * 40, "path": "batches/work.json"}
        self.order = {"id": "AR-TASK-f", "action": "resume-task", "task_id": "f",
                      "state": "completed", "deliver_to": "practice", "published_result": effect,
                      "coordination": {"eligibility": "eligible", "task_status": "pending",
                                       "finding_id": "f", "request_id": "r"}}
        self.delivery = {**effect, "order_id": self.order["id"], "target": "practice", "received": True}
        self.observed = {"inboxes": {"knowledge-radar": [self.order]}, "deliveries": [self.delivery]}

    def action(self):
        return chocor_reconciliation(self.observed)["tasks"][0]["action"]

    def test_completed_and_received_only_prompts_review(self):
        before = copy.deepcopy(self.observed)
        self.assertEqual(self.action(), "review_task_closure")
        self.assertEqual(self.observed, before)

    def test_work_receipt_still_needed(self):
        self.order["state"] = "received"
        self.assertEqual(self.action(), "awaiting_work_receipt")

    def test_wrong_delivery_does_not_count(self):
        for key, wrong in (("received", False), ("order_id", "other"), ("target", "screen"),
                           ("reference", "c" * 40), ("result_blob", "c" * 40)):
            with self.subTest(key=key):
                self.observed["deliveries"] = [{**self.delivery, key: wrong}]
                self.assertEqual(self.action(), "awaiting_delivery_receipt")

    def test_order_without_delivery_requirement(self):
        del self.order["deliver_to"]
        self.assertEqual(self.action(), "review_task_closure")

    def test_no_proposal_for_missing_proof_non_task_or_ineligible_task(self):
        entries = [
            {**self.order, "published_result": None},
            {**self.order, "action": "review-handoff"},
            {**self.order, "coordination": {**self.order["coordination"], "task_status": "done"}},
            {**self.order, "coordination": {**self.order["coordination"], "eligibility": "reassigned"}},
            {**self.order, "coordination": {**self.order["coordination"], "eligibility": "waiting_dependencies"}},
        ]
        self.observed["inboxes"]["knowledge-radar"] = entries
        self.assertEqual(chocor_reconciliation(self.observed)["tasks"], [])

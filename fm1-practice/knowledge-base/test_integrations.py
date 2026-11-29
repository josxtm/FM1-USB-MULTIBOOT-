import unittest

from cho.integrations import integrated_claims, verify_integrations
from cho.router import SECTIONS


class IntegrationVerificationTests(unittest.TestCase):
    repo = "josxtm/FM1-USB-MULTIBOOT-"
    branch = "feat/screen"
    change = "1" * 40
    head = "2" * 40

    def setUp(self):
        self.inventory = {"screen": {"branch": self.branch}}
        self.calls = []
        self.responses = {
            "/pulls/42": {"merged": True, "base": {"ref": self.branch}, "merge_commit_sha": self.change},
            f"/git/ref/heads/{self.branch}": {"object": {"type": "commit", "sha": self.head}},
            f"/compare/{self.change}...{self.head}": {
                "status": "ahead", "merge_base_commit": {"sha": self.change}},
        }

    def get(self, path):
        suffix = path.removeprefix(f"/repos/{self.repo}")
        self.calls.append(suffix)
        if suffix not in self.responses:
            raise ValueError("HTTP 404")
        return self.responses[suffix]

    def verify(self, reference="pull/42", repo=None):
        claim = {"project": "screen", "module": "display.screen",
                 "reference": f"https://github.com/{repo or self.repo}/{reference}"}
        return verify_integrations([claim], self.inventory, self.repo, self.get)["claims"][0]

    def test_merged_pr_and_commit_use_current_branch_sha(self):
        for reference in ("pull/42", f"commit/{self.change}"):
            with self.subTest(reference=reference):
                result = self.verify(reference)
                self.assertEqual(result["status"], "verified")
                self.assertEqual(result["branch_head"], self.head)
                self.assertEqual(result["commit"], self.change)

    def test_rejects_open_pr_wrong_branch_and_foreign_repo(self):
        pr = self.responses["/pulls/42"]
        for changes, reason in (({"merged": False}, "no está fusionada"),
                                ({"base": {"ref": "main"}}, "otra rama")):
            with self.subTest(changes=changes):
                self.responses["/pulls/42"] = {**pr, **changes}
                self.assertIn(reason, self.verify()["reason"])
        self.assertIn("otro repositorio", self.verify(repo="other/repo")["reason"])

    def test_rejects_diverged_commit_or_missing_reference(self):
        self.responses[f"/compare/{self.change}...{self.head}"]["status"] = "diverged"
        self.assertIn("historial", self.verify()["reason"])
        self.assertIn("404", self.verify("pull/43")["reason"])

    def test_includes_events_and_original_batch_claims(self):
        reference = f"https://github.com/{self.repo}/commit/{self.change}"
        inputs = {section: [] for section in SECTIONS}
        inputs["catalogue"].append({"name": "fixture", "module": "display.screen",
                                    "batch": "fixture.json", "integration_reference": reference,
                                    "integration_status": {"screen": "integrated", "practice": "pending"}})
        state = {"projects": {"screen": [{"kind": "integrated", "event_id": "event",
                                         "module": "display.screen", "reference": reference}]}}
        report = verify_integrations(integrated_claims(inputs, state), self.inventory, self.repo, self.get)
        self.assertEqual({row["status"] for row in report["claims"]}, {"verified"})
        self.assertEqual(len(report["claims"]), 2)
        self.assertEqual(len(self.calls), 2)

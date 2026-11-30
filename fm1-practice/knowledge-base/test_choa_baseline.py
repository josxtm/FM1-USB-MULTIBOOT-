import hashlib
import io
import json
import unittest
import zipfile

from choa_baseline import retrieve, retrieve_optional, WORKFLOW, BRANCH
import subprocess

BASE = "a" * 40


def fixture():
    payload = json.dumps({"schema": 1, "producer": "CHOA", "consumer": "CHOCOR",
                          "source_commit": BASE, "findings": []}).encode()
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("choa-chocor-handoff.json", payload)
    raw = stream.getvalue()
    run = {"id": 1, "run_number": 2, "path": WORKFLOW, "event": "push",
           "head_branch": BRANCH, "head_sha": BASE, "conclusion": "success"}
    meta = {"id": 3, "name": "FM1-PRACTICE-KNOWLEDGE-v2.1.1-r1",
            "expired": False, "digest": "sha256:" + hashlib.sha256(raw).hexdigest(),
            "size_in_bytes": len(raw), "workflow_run": {"id": 1}}
    def api(path):
        if path.startswith("/workflows/"):
            return json.dumps({"workflow_runs": [run]}).encode()
        if path.startswith("/runs/"):
            return json.dumps({"artifacts": [meta]}).encode()
        if path == "/artifacts/3":
            return json.dumps(meta).encode()
        if path == "/artifacts/3/zip":
            return raw
        raise AssertionError(path)
    return api, run, meta, payload


class BaselineTests(unittest.TestCase):
    def test_exact_verified_baseline(self):
        api, _, _, payload = fixture()
        status, result = retrieve(BASE, api)
        self.assertEqual(status["state"], "verified")
        self.assertEqual(status["artifact_id"], 3)
        self.assertEqual(result, payload)

    def test_missing_or_unrelated_run(self):
        api, run, _, _ = fixture()
        run["head_sha"] = "b" * 40
        self.assertEqual(retrieve(BASE, api)[0]["state"], "unavailable")
        self.assertIsNone(retrieve("", api)[1])

    def test_expired_artifact_is_not_reused(self):
        api, _, meta, _ = fixture()
        meta["expired"] = True
        self.assertIsNone(retrieve(BASE, api)[1])

    def test_corrupt_archive_fails(self):
        api, _, meta, _ = fixture()
        meta["digest"] = "sha256:" + "0" * 64
        with self.assertRaises(ValueError):
            retrieve(BASE, api)

    def test_wrong_artifact_run_fails(self):
        api, _, meta, _ = fixture()
        meta["workflow_run"]["id"] = 2
        with self.assertRaises(ValueError):
            retrieve(BASE, api)

    def test_invalid_base_fails(self):
        api, _, _, _ = fixture()
        with self.assertRaises(ValueError):
            retrieve("invalid", api)

    def test_bad_optional_digest_rejected_without_stopping_audit(self):
        api, _, meta, _ = fixture()
        meta["digest"] = "sha256:" + "0" * 64
        status, payload = retrieve_optional(BASE, api)
        self.assertIsNone(payload)
        self.assertEqual(status["state"], "rejected_fallback_full_inventory")

    def test_api_unavailable_falls_back_without_leaking_response(self):
        def api(path):
            raise subprocess.CalledProcessError(1, ["gh"], output=b"untrusted response")
        status, payload = retrieve_optional(BASE, api)
        self.assertIsNone(payload)
        self.assertEqual(status["state"], "rejected_fallback_full_inventory")
        self.assertNotIn("untrusted response", str(status))

    def test_optional_valid_baseline_still_verified(self):
        api, _, _, payload = fixture()
        status, actual = retrieve_optional(BASE, api)
        self.assertEqual(status["state"], "verified")
        self.assertEqual(actual, payload)

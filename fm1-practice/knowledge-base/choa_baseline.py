#!/usr/bin/env python3
"""Retrieve a verified CHOA baseline for the exact documentary base commit."""
import argparse
import hashlib
import io
import json
import re
import subprocess
import zipfile
from pathlib import Path
from urllib.parse import urlencode

from cho.delta import validate
from cho.reporter import write_json

WORKFLOW = ".github/workflows/fm1-practice-knowledge.yml"
BRANCH = "docs/fm1-practice"
PREFIX = "FM1-PRACTICE-KNOWLEDGE-v"
MAX_ARCHIVE = 100_000_000
MAX_HANDOFF = 10_000_000


def retrieve(base, api):
    status = {"schema": 1, "base_commit": base or None, "state": "unavailable",
              "reason": "No exact successful baseline", "run_id": None, "artifact_id": None}
    if not base or re.fullmatch(r"0{40}", base):
        status["reason"] = "No base commit provided"
        return status, None
    if not re.fullmatch(r"[a-f0-9]{40}", base):
        raise ValueError("Invalid baseline commit")
    query = urlencode({"branch": BRANCH, "event": "push", "status": "success",
                       "head_sha": base, "per_page": 100})
    runs = json.loads(api("/workflows/fm1-practice-knowledge.yml/runs?" + query))["workflow_runs"]
    candidates = [run for run in runs if run.get("path") == WORKFLOW
                  and run.get("event") == "push" and run.get("head_branch") == BRANCH
                  and run.get("head_sha") == base and run.get("conclusion") == "success"]
    for run in sorted(candidates, key=lambda row: (row["run_number"], row.get("run_attempt", 1)), reverse=True):
        rid = run["id"]
        artifacts = json.loads(api(f"/runs/{rid}/artifacts?per_page=100"))["artifacts"]
        matches = [a for a in artifacts if a["name"].startswith(PREFIX)
                   and not a.get("expired") and a.get("digest")]
        if not matches:
            continue
        if len(matches) != 1:
            raise ValueError("Ambiguous baseline artifacts")
        aid = matches[0]["id"]
        meta = json.loads(api(f"/artifacts/{aid}"))
        if (meta["id"] != aid or meta["workflow_run"]["id"] != rid
                or meta["name"] != matches[0]["name"] or meta.get("expired")
                or meta.get("digest") != matches[0]["digest"]):
            raise ValueError("Baseline artifact identity mismatch")
        if not 0 < meta["size_in_bytes"] <= MAX_ARCHIVE:
            raise ValueError("Baseline archive size outside limits")
        raw = api(f"/artifacts/{aid}/zip")
        if len(raw) > MAX_ARCHIVE or "sha256:" + hashlib.sha256(raw).hexdigest() != meta["digest"]:
            raise ValueError("Baseline archive digest mismatch")
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = [item for item in archive.infolist() if item.filename == "choa-chocor-handoff.json"]
            if len(members) != 1 or members[0].file_size > MAX_HANDOFF:
                raise ValueError("Invalid baseline handoff member")
            payload = archive.read(members[0])
        handoff = json.loads(payload)
        validate(handoff)
        if handoff["source_commit"] != base:
            raise ValueError("Baseline handoff commit mismatch")
        status.update(state="verified", reason=None, run_id=rid, artifact_id=aid,
                      artifact_digest=meta["digest"], handoff_sha256=hashlib.sha256(payload).hexdigest())
        return status, payload
    return status, None


def retrieve_optional(base, api):
    """Reject untrusted historical input; leave current audit runnable."""
    try:
        return retrieve(base, api)
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError,
            zipfile.BadZipFile, RuntimeError) as exc:
        # Keep the error class, not remote response text or credentials.
        return {"schema": 1, "base_commit": base or None,
                "state": "rejected_fallback_full_inventory",
                "reason": type(exc).__name__ + ": optional baseline rejected",
                "run_id": None, "artifact_id": None}, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="")
    parser.add_argument("--repository", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--status", type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repository):
        parser.error("Invalid repository")
    def api(endpoint):
        return subprocess.check_output(["gh", "api", f"repos/{args.repository}/actions" + endpoint],
                                       timeout=60)
    # Use a unique runner temp path; never leave an old baseline available on failure.
    args.out.unlink(missing_ok=True)
    status, payload = retrieve_optional(args.base, api)
    if payload is not None:
        args.out.write_bytes(payload)
    write_json(args.status, status)
    print("CHOA baseline:", status["state"], status["base_commit"], status["reason"] or "")


if __name__ == "__main__":
    main()

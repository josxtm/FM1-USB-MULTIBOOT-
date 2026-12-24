#!/usr/bin/env python3
"""N2 candidate: inspect two exact public E05/E06 historical summaries offline."""
from __future__ import annotations
import json
from pathlib import Path
import sys
# Trusted N1 checkout, not a plugin discovery path.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nexus as n

SOURCE = "7c4341d24bcd352a47817a4388d4bf32b0e926cb"
SNAPSHOTS = {
    "requests": ("evidence/EMU-SVC-E06/public-request-results.json",
        "589c187d2d60e9115e4c6cb6e932b999c1ae4df9200dc0777169eafa920d22aa"),
    "profiles": ("evidence/EMU-SVC-F01/hosted-profile-matrix.json",
        "eb5c0651b045457cb8b7e7912394de984dbdde050bd554edb019e09afabf67ca"),
}

def inspect(kind, raw):
    path, pin = SNAPSHOTS[kind]
    if n.digest(raw) != pin:
        raise n.Blocked("historical snapshot SHA-256 mismatch; new evidence requires review")
    doc = n.decode(raw)
    n.need(doc["schema"] == "fm1.execution.evidence/v1", "unexpected schema")
    if kind == "requests":
        observations = []
        for case in doc["cases"]:
            r = case["result"]
            observations.append({
                "run_id": case["run_id"], "job_id": case["job_id"],
                "source_commit": r["source_commit"], "profile": r["profile"],
                "consumer_label": r["consumer_label"], "reported_status": r["status"],
                "request_sha256": r["request_sha256"], "reported_receipt_sha256": r["receipt_sha256"],
                "reported_capabilities": r["capabilities"],
                "reported_cross_runner_durability": r["cross_runner_durability"],
            })
        payload = {"observations": observations}
    else:
        profiles = [{"profile": k, "reported_status": v["status"],
                     "reported_capabilities": v["capabilities"],
                     "reported_receipt_sha256": v["receipt_sha256"]}
                    for k,v in sorted(doc["matrix"].items())]
        profiles.insert(0, {"profile": doc["prior_felucca"]["profile"],
                           "reported_status": doc["prior_felucca"]["status"],
                           "run_id": doc["prior_felucca"]["run"],
                           "reported_capabilities": None})
        payload = {"historical_run_id": doc["hosted_run"], "historical_job_id": doc["job"],
                   "reported_profiles": profiles, "historical_remaining": doc["remaining"]}
    return {"schema": "fm1.nexus.history/v1", "version": "0.2.0-dev",
            "status": "HISTORICAL_SNAPSHOT_MATCHED", "kind": kind,
            "source_commit": SOURCE, "source_path": path, "source_sha256": pin,
            "reported_snapshot_status": doc["status"],
            "fresh_execution": "NOT_EXECUTED", "physical": "NOT_EXECUTED",
            "receipt_verification": "NOT_EXECUTED", "live_status": "UNKNOWN",
            "production_admission": "NOT_GRANTED", **payload}

def main(argv=None):
    try:
        p = n.Parser(description=__doc__)
        p.add_argument("--workspace", required=True)
        p.add_argument("kind", choices=sorted(SNAPSHOTS))
        p.add_argument("file", help="workspace-relative copy of the exact archived public summary")
        a = p.parse_args(argv)
        result = inspect(a.kind, n.bounded_read(a.workspace,a.file,n.MAX_JSON))
        code = 0
    except n.Blocked as exc:
        result, code = {"status":"BLOCKED", "reason":str(exc)}, 3
    except (n.Rejected, OSError, ValueError, UnicodeError, RecursionError, KeyError, TypeError):
        result, code = {"status":"REJECTED", "reason":"invalid or inaccessible input"}, 2
    result.update(schema="fm1.nexus.history/v1", version="0.2.0-dev",
                  fresh_execution="NOT_EXECUTED", physical="NOT_EXECUTED",
                  receipt_verification="NOT_EXECUTED", live_status="UNKNOWN",
                  production_admission="NOT_GRANTED")
    print(json.dumps(result, sort_keys=True, ensure_ascii=True, allow_nan=False))
    return code

if __name__ == "__main__":
    raise SystemExit(main())

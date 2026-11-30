"""Authenticated CHOA evidence, deterministic dispatch and recovery from published effects."""
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

from cho.registry import identifier, require

ROOT = "fm1-practice/knowledge-base/"
ACTIONS = "/repos/josxtm/FM1-USB-MULTIBOOT-/actions"
AUDIT_WORKFLOW = ".github/workflows/fm1-practice-knowledge.yml"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def seal_path(kb, key):
    require(isinstance(key, str) and re.fullmatch(r"[a-f0-9]{64}", key), "invalid handoff digest")
    return kb / "auto-resolved" / "handoffs" / (key + ".json")


def load_seal(kb, key):
    path = seal_path(kb, key)
    seal = read(path)
    require(digest(canonical(seal)) == key, "wrong handoff seal")
    return seal


def verify_new_seal(path):
    """Run on admission to the documentary branch; keep the verified extract after expiry."""
    seal = read(path)
    require(path.stem == digest(canonical(seal)), "handoff filename mismatch")
    rid, aid = seal["run_id"], seal["artifact_id"]
    require(type(rid) is int and rid > 0 and type(aid) is int and aid > 0, "Actions IDs")
    def api(endpoint):
        return subprocess.check_output(["gh", "api", ACTIONS + endpoint])
    run = json.loads(api(f"/runs/{rid}"))
    meta = json.loads(api(f"/artifacts/{aid}"))
    require(run["path"] == AUDIT_WORKFLOW and run["event"] == "push" and
            run["head_branch"] == "docs/fm1-practice" and run["conclusion"] == "success" and
            run["head_sha"] == seal["source_commit"] and meta["workflow_run"]["id"] == rid,
            "wrong workflow, branch, revision or artifact")
    raw = api(f"/artifacts/{aid}/zip")
    require("sha256:" + digest(raw) == meta["digest"], "artifact digest mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        payload = archive.read("choa-chocor-handoff.json")
    handoff = json.loads(payload)
    require(handoff["source_commit"] == run["head_sha"] and handoff["producer"] == "CHOA" and
            handoff["consumer"] == "CHOCOR" and digest(payload) == seal["handoff_sha256"] and
            seal["finding"] in handoff["findings"], "finding does not match CI handoff")


def check_spec(spec, node="node"):
    require(isinstance(spec, dict), "missing result contract")
    path = spec.get("path", "")
    if isinstance(path, str):
        path = path.replace("{node}", node)
    require(isinstance(path, str) and re.fullmatch(r"(?:[a-zA-Z0-9_-]+/)+[a-zA-Z0-9_.-]+[.]json", path),
            "invalid result path")
    require(not path.startswith(("auto-resolved/orders/", "auto-resolved/accepted/", "auto-resolved/handoffs/")),
            "control records cannot be work results")
    checks = spec.get("equals")
    require(isinstance(checks, dict) and checks and all(isinstance(k, str) and k.startswith("/")
            and k != "/" for k in checks), "missing machine-readable acceptance criteria")


def value_at(doc, pointer):
    for raw in pointer[1:].split("/"):
        key = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(doc, list):
            require(re.fullmatch(r"0|[1-9][0-9]*", key) and int(key) < len(doc), "invalid list index")
            doc = doc[int(key)]
        else:
            require(isinstance(doc, dict) and key in doc, f"missing result field {pointer}")
            doc = doc[key]
    return doc


def generated(kb, edges, task_context, blob_id):
    orders = {}
    paths = set()
    for path in sorted((kb / "auto-resolved/accepted").glob("*.json")):
        record = read(path)
        key, node = record["task_id"], record["node"]
        require(identifier(key) and key == path.stem and node != "agenda" and
                f"orders:{node}:order" in edges, "invalid accepted assignment")
        seal = load_seal(kb, record["seal"])
        finding = seal["finding"]
        require(record["schema"] == 1 and finding["tracked_by"] == key and
                finding["finding_id"] == record["finding_id"] and
                finding["candidate_requests"] == [record["request_id"]], "ambiguous or untracked finding")
        ctx = task_context(key, node, kb / "coordination")
        check_spec(record["result"])
        require(record["result"]["path"] not in paths, "duplicate result path")
        paths.add(record["result"]["path"])
        delivery = record.get("deliver_to")
        require(delivery is None or f"kb:{delivery}:index" in edges, "unknown delivery route")
        for action, prefix in [("review-handoff", "AR-REVIEW-"), ("resume-task", "AR-TASK-")]:
            order = {"schema": 1, "id": prefix + key, "targets": [node], "priority": record["priority"],
                     "mode": "once", "action": action, "objective": record["objective"],
                     "acceptance": record["acceptance"], "task_id": key, "request_id": record["request_id"],
                     "finding_id": finding["finding_id"], "seal": record["seal"],
                     "authorization_blob": blob_id(path.read_bytes())}
            if action == "resume-task":
                order.update(result=record["result"], review_id="AR-REVIEW-" + key, deliver_to=delivery)
            require(order["priority"] in ("low","normal","high","urgent") and
                    all(isinstance(order[k], str) and order[k].strip() for k in ("objective","acceptance")),
                    "invalid accepted order")
            if (ctx["finding_id"], ctx["request_id"], ctx["module"]) != (order["finding_id"], order["request_id"], finding["module"]):
                ctx = dict(ctx, eligibility="reassigned")
            orders[order["id"]] = dict(order, blob=blob_id(canonical(order)), coordination=ctx)
    return orders


def admit_assignment(kb, path, task_context):
    a = read(path)
    ctx = task_context(a["task_id"], a["node"], kb / "coordination")
    seal = load_seal(kb, a["seal"])
    request = read(kb / "coordination/requests" / (ctx["request_id"] + ".json"))
    require(ctx["eligibility"] == "eligible" and ctx["finding_id"] == a["finding_id"] and
            ctx["request_id"] == a["request_id"] and request["destination_project"] == a["node"] and
            ctx["module"] == seal["finding"]["module"], "assignment is not currently eligible for this receiver")


def published_result(kb, git, order, node):
    """The first integration of this path is the effect's stable recovery key."""
    spec = order.get("result")
    check_spec(spec, node)
    path = spec["path"].replace("{node}", node)
    filename = ROOT + path
    revisions = git("log", "--first-parent", "--diff-filter=A", "--format=%H", "HEAD",
                    "--", ":(top)" + filename).decode().splitlines()
    if not revisions:
        return None
    require(len(revisions) == 1, f"recreated work result: {filename}")
    ref = revisions[0]
    parent = ref + "^1"
    if "authorization_blob" in order:
        acceptance = ROOT + "auto-resolved/accepted/" + order["task_id"] + ".json"
        require(git("rev-parse", parent + ":" + acceptance).decode().strip() == order["authorization_blob"],
                "effect predates the accepted assignment")
        def at(folder, key):
            require(identifier(key), "invalid reference ID")
            return json.loads(git("show", f"{parent}:{ROOT}coordination/{folder}/{key}.json"))
        task = at("tasks", order["task_id"])
        request = at("requests", order["request_id"])
        require(task["project"] == node and task["finding_id"] == order["finding_id"] and
                task["request_id"] == order["request_id"] and task["status"] in {"pending", "in_progress"}
                and request["status"] in {"pending", "accepted", "in_progress"}
                and all(at("requests", dep)["status"] in {"validated","closed"} for dep in request["dependencies"]),
                "assignment was not eligible when this work was published")
    else:
        source = ROOT + "auto-resolved/orders/" + order["id"] + ".json"
        require(git("rev-parse", parent + ":" + source).decode().strip() == order["blob"],
                "work predates the authorized order")
    blob = git("rev-parse", f"{ref}:{filename}").decode().strip()
    require(blob == git("rev-parse", "HEAD:" + filename).decode().strip(), "published work was rewritten")
    data = json.loads(git("cat-file", "blob", blob))
    proof = data["auto_resolved"]
    expected = {"order_id": order["id"], "order_blob": order["blob"], "node": node}
    for key in ("task_id", "request_id", "finding_id"):
        if key in order:
            expected[key] = order[key]
    require(all(proof.get(k) == v for k,v in expected.items()), "result belongs to another order or task")
    for pointer, value in spec["equals"].items():
        require(canonical(value_at(data, pointer)) == canonical(value), f"acceptance failed: {pointer}")
    return {"reference": ref, "result_blob": blob, "path": path,
            "timestamp": datetime.fromtimestamp(int(git("show", "-s", "--format=%ct", ref)), timezone.utc).isoformat()}


def validate_review(kb, order, event):
    seal = load_seal(kb, order["seal"])
    require(seal["source_commit"] == event["reference"] and seal["finding"]["finding_id"] ==
            order["finding_id"] == event.get("finding_id") and seal["run_id"] == event.get("run_id"),
            "wrong CHOA run, finding or revision")


def admit_changes(base, kb, task_context):
    """Executed by the existing read-only synchronizer on PR and push."""
    def changes(*args):
        return subprocess.check_output(["git", "diff", "--no-renames", *args, base, "HEAD", "--",
                                        ROOT + "auto-resolved"]).decode().splitlines()
    protected = ("auto-resolved/orders/", "auto-resolved/accepted/", "auto-resolved/handoffs/")
    for filename in changes("--name-only", "--diff-filter=MDT"):
        require(not filename.removeprefix(ROOT).startswith(protected), "immutable dispatch record: " + filename)
    for filename in changes("--name-only", "--diff-filter=A"):
        relative = filename.removeprefix(ROOT)
        if relative.startswith("auto-resolved/handoffs/"):
            verify_new_seal(kb / relative)
        elif relative.startswith("auto-resolved/accepted/"):
            admit_assignment(kb, kb / relative, task_context)

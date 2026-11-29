"""Turn CHOA audit findings into CHOCOR task proposals."""
import hashlib
import json
from collections import defaultdict

from .reporter import write_json, write_markdown

ACTIVE = {"pending", "accepted", "in_progress", "blocked", "answered", "validated"}


def finding(kind, module, identity, evidence, objective):
    fingerprint = json.dumps([kind, module, identity], ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(fingerprint.encode()).hexdigest()[:24]
    return {"finding_id": f"choa-{digest}", "kind": kind, "module": module,
            "identity": identity, "evidence": evidence, "objective": objective}


def build_handoff(audit, conflicts, dependencies, coordination):
    findings = {}
    for row in conflicts:
        entry = finding("conflict", row["identity"][0], [row["kind"], row["identity"]],
                        [], "Revisar las variantes y documentar la decisión de integración.")
        current = findings.setdefault(entry["finding_id"], entry)
        evidence = {key: row[key] for key in ("selected_batch", "rejected_batch", "fields")}
        if evidence not in current["evidence"]:
            current["evidence"].append(evidence)
    for row in audit["unassigned_records"]:
        entry = finding("unassigned", row["module"],
                        [row["kind"], row["batch"], row["name"], row.get("goal")], [row],
                        "Revisar y declarar los destinos con evidencia del alcance.")
        findings[entry["finding_id"]] = entry
    for module in dependencies["blocked_modules"]:
        entry = finding("dependency_blocked", module, module,
                        [edge for edge in dependencies["edges"] if edge["source"] == module],
                        "Revisar las dependencias requeridas o de integración del módulo.")
        findings[entry["finding_id"]] = entry

    requests = defaultdict(list)
    for request in coordination["requests"]:
        if request["status"] in ACTIVE:
            requests[request["module"]].append(request)
    tasks = {task["finding_id"]: task for task in coordination["tasks"] if "finding_id" in task}
    proposals = []
    for key, entry in sorted(findings.items()):
        candidates = requests[entry["module"]]
        entry["candidate_requests"] = sorted(row["request_id"] for row in candidates)
        if task := tasks.get(key):
            entry["tracked_by"] = task["task_id"]
        elif len(candidates) == 1:
            request = candidates[0]
            proposals.append({"task_id": key, "finding_id": key, "request_id": request["request_id"],
                              "project": request["destination_project"], "objective": entry["objective"],
                              "status": "pending"})

    return {"schema": 1, "producer": "CHOA", "consumer": "CHOCOR",
            "source_commit": audit["source_commit"], "findings": [findings[key] for key in sorted(findings)],
            "task_proposals": proposals, "tracked_findings": [
                {"finding_id": key, "task_id": task["task_id"], "task_status": task["status"],
                 "observed": key in findings} for key, task in sorted(tasks.items())
            ]}


def publish_handoff(out, report):
    write_json(out / "choa-chocor-handoff.json", report)
    lines = ["# Intercambio CHOA → CHOCOR", "",
             f"Commit auditado `{report['source_commit']}`", "",
             f"- Hallazgos observados · {len(report['findings'])}",
             f"- Propuestas de tarea · {len(report['task_proposals'])}",
             f"- Hallazgos con tarea registrada · {len(report['tracked_findings'])}", ""]
    for task in report["task_proposals"]:
        lines.append(f"- `{task['task_id']}` · `{task['request_id']}` · {task['objective']}")
    write_markdown(out / "choa-chocor-handoff.md", lines)

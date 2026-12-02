"""Advisory queue derived from validated persistent CHOCOR records."""
from .reporter import write_json, write_markdown

PRIORITY = {"urgent": 0, "high": 1, "normal": 2, "low": 3}
TERMINAL = {"done", "cancelled"}
ACTIVE_REQUESTS = {"pending", "accepted", "in_progress"}


def build_queue(coordination, handoff):
    requests = {r["request_id"]: r for r in coordination["requests"]}
    findings = {f["finding_id"]: f for f in handoff["findings"]}
    rows = []
    for task in coordination["tasks"]:
        request = requests[task["request_id"]]
        blocked_by = sorted(request["blocked_by"])
        finding_id = task.get("finding_id")
        if task["status"] in TERMINAL:
            state = "terminal"
        elif task["project"] != request["destination_project"]:
            state = "owner_review"
        elif blocked_by:
            state = "waiting_dependencies"
        elif task["status"] == "blocked" or request["status"] == "blocked":
            state = "blocked"
        elif request["status"] not in ACTIVE_REQUESTS:
            state = "inactive_request"
        elif finding_id and finding_id not in findings:
            state = "finding_not_observed"
        else:
            state = "candidate_for_review"
        rows.append({"task_id": task["task_id"], "request_id": request["request_id"],
                     "project": task["project"], "module": request["module"],
                     "priority": request["priority"], "task_status": task["status"],
                     "request_status": request["status"], "finding_id": finding_id,
                     "blocked_by": blocked_by, "state": state,
                     "objective": task["objective"],
                     "acceptance_criteria": request["acceptance_criteria"]})
    rows.sort(key=lambda r: (PRIORITY[r["priority"]], r["project"], r["task_id"]))
    return summarize_queue({
        "schema": 1, "source_commit": handoff["source_commit"], "tasks": rows,
        "unaccepted_proposals": sorted(p["task_id"] for p in handoff["task_proposals"]),
        "scope": "Advisory only. Not dispatch authority; respect pauses, accepted orders and node permissions.",
    })


def summarize_queue(report):
    counts = dict.fromkeys(("terminal", "owner_review", "waiting_dependencies", "blocked",
                            "inactive_request", "finding_not_observed", "candidate_for_review"), 0)
    by_project, next_review = {}, {}
    for row in report["tasks"]:
        state = row["state"]
        counts[state] = counts.get(state, 0) + 1
        by_project.setdefault(row["project"], []).append(row["task_id"])
        if state == "candidate_for_review":
            next_review.setdefault(row["project"], row["task_id"])
    return {**report, "counts": counts, "by_project": by_project, "next_review_by_project": next_review}


def reconcile_queue(queue, observer):
    """Use only the full observer output tied to this audit checkout."""
    if queue.get("source_commit") != observer["handoff"]["source_commit"]:
        raise ValueError("CHOCOR queue and observer audit different commits")
    evidence = {}
    for row in observer["chocor_reconciliation"]["tasks"]:
        key = (row["task_id"], row["request_id"], row["finding_id"], row["owner"], row["task_status"])
        evidence.setdefault(key, []).append(row)
    tasks = []
    for row in queue["tasks"]:
        if "audit_state" in row:
            row = {**row, "state": row["audit_state"]}
            del row["audit_state"], row["verified_orders"]
        key = (row["task_id"], row["request_id"], row["finding_id"], row["project"], row["task_status"])
        matches = evidence.get(key, [])
        if matches and row["state"] in {"candidate_for_review", "finding_not_observed"}:
            row = {**row, "audit_state": row["state"], "state": matches[0]["action"] if len(matches) == 1 else "review_multiple_effects",
                   "verified_orders": [match["order_id"] for match in matches]}
        tasks.append(row)
    return summarize_queue({**queue, "tasks": tasks, "observation_commit": observer["dashboard_commit"]})


def publish_queue(out, coordination, handoff):
    report = build_queue(coordination, handoff)
    write_queue(out, report)
    return report


def write_queue(out, report):
    write_json(out / "chocor-task-queue.json", report)
    lines = ["# CHOCOR: cola de revisión", "", f"Commit: {report['source_commit']}",
             "", "No autoriza ejecución, reactivación, cierre ni reasignación.", ""]
    if "observation_commit" in report:
        lines.extend([f"Estado de nodos: {report['observation_commit']}", ""])
    lines.extend(["| Estado | Total |", "|---|---:|"])
    lines.extend(f"| {state} | {count} |" for state, count in report["counts"].items())
    lines.extend(["", "## Tareas por prioridad", ""])
    lines.extend(f"- {row['priority']} · {row['state']} · {row['project']} · {row['task_id']}"
                 for row in report["tasks"] if row["state"] != "terminal")
    write_markdown(out / "chocor-task-queue.md", lines)

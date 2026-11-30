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
    counts = dict.fromkeys(("terminal", "owner_review", "waiting_dependencies", "blocked",
                            "inactive_request", "finding_not_observed", "candidate_for_review"), 0)
    by_project = {}
    for row in rows:
        counts[row["state"]] += 1
        by_project.setdefault(row["project"], []).append(row["task_id"])
    # Each owner can examine its next independent candidate without waiting
    # for a higher priority task that is blocked. This never grants authority.
    next_review = {}
    for row in rows:
        if row["state"] == "candidate_for_review":
            next_review.setdefault(row["project"], row["task_id"])
    return {"schema": 1, "source_commit": handoff["source_commit"], "counts": counts,
            "tasks": rows, "by_project": by_project, "next_review_by_project": next_review,
            "unaccepted_proposals": sorted(p["task_id"] for p in handoff["task_proposals"]),
            "scope": "Advisory only. Not dispatch authority; respect pauses, accepted orders and node permissions."}


def publish_queue(out, coordination, handoff):
    report = build_queue(coordination, handoff)
    write_json(out / "chocor-task-queue.json", report)
    lines = ["# CHOCOR: cola de revisión", "", f"Commit: {report['source_commit']}",
             "", "No autoriza ejecución, reactivación, cierre ni reasignación.", "",
             "| Estado | Total |", "|---|---:|"]
    lines.extend(f"| {state} | {count} |" for state, count in report["counts"].items())
    lines.extend(["", "## Tareas por prioridad", ""])
    lines.extend(f"- {row['priority']} · {row['state']} · {row['project']} · {row['task_id']}"
                 for row in report["tasks"] if row["state"] != "terminal")
    write_markdown(out / "chocor-task-queue.md", lines)
    return report

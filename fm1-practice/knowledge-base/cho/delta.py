"""Read-only comparison of complete CHOA handoffs; never suppress the full audit."""
import hashlib
import json

from .reporter import write_json, write_markdown

KINDS = {"conflict": "review", "unassigned": "high", "dependency_blocked": "high"}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def validate(report):
    if (not isinstance(report, dict) or report.get("schema") != 1
            or report.get("producer") != "CHOA" or report.get("consumer") != "CHOCOR"
            or not isinstance(report.get("source_commit"), str)
            or not report["source_commit"]
            or not isinstance(report.get("findings"), list)):
        raise ValueError("Invalid CHOA handoff")
    records = {}
    for row in report["findings"]:
        if (not isinstance(row, dict) or not isinstance(row.get("finding_id"), str)
                or not row["finding_id"] or row["finding_id"] in records
                or not isinstance(row.get("kind"), str) or not isinstance(row.get("module"), str)
                or not isinstance(row.get("evidence"), list)):
            raise ValueError("Invalid or duplicate CHOA finding")
        normalized = dict(row)
        normalized["evidence"] = sorted(row["evidence"], key=canonical)
        if isinstance(row.get("candidate_requests"), list):
            normalized["candidate_requests"] = sorted(row["candidate_requests"])
        records[row["finding_id"]] = normalized
    return records


def compare(current, previous=None):
    now = validate(current)
    before = validate(previous) if previous is not None else {}
    result = {"schema": 1, "source_commit": current["source_commit"],
              "current_sha256": digest(current), "baseline_commit": None,
              "baseline_sha256": None, "mode": "initial_inventory",
              "counts": {}, "findings": [],
              "scope": "Triage only. Not a substitute for full audit; absent is not resolved."}
    if previous is not None:
        result.update(mode="comparison", baseline_commit=previous["source_commit"],
                      baseline_sha256=digest(previous))
    counts = dict.fromkeys(("initial", "new", "changed", "unchanged", "not_observed"), 0)
    for key in sorted(set(now) | set(before)):
        old, new = before.get(key), now.get(key)
        if new is None:
            state = "not_observed"
        elif previous is None:
            state = "initial"
        elif old is None:
            state = "new"
        elif digest(old) != digest(new):
            state = "changed"
        else:
            state = "unchanged"
        row = new if new is not None else old
        counts[state] += 1
        result["findings"].append({
            "finding_id": key, "module": row["module"], "kind": row["kind"],
            "triage": KINDS.get(row["kind"], "review"), "change": state,
            "previous_sha256": digest(old) if old is not None else None,
            "current_sha256": digest(new) if new is not None else None,
            "tracked_by": row.get("tracked_by"),
        })
    result["counts"] = counts
    return result


def publish_delta(out, current, previous=None):
    # A bad optional baseline cannot disable an otherwise valid full audit.
    # Validate current separately: never hide an invalid current handoff.
    validate(current)
    baseline_error = None
    if previous is not None:
        try:
            validate(previous)
        except (ValueError, TypeError) as exc:
            baseline_error = type(exc).__name__ + ": invalid historical handoff"
            previous = None
    report = compare(current, previous)
    if baseline_error:
        report["baseline_status"] = "rejected_fallback_full_inventory"
        report["baseline_error"] = baseline_error
    write_json(out / "choa-findings-delta.json", report)
    lines = ["# CHOA: cambios de hallazgos", "", f"Modo: {report['mode']}",
             f"Commit actual: {report['source_commit']}",
             f"Base: {report['baseline_commit'] or 'sin línea base'}",
             f"Estado base: {report.get('baseline_status', 'normal')}", "",
             "No observado no equivale a resuelto. La auditoría completa sigue siendo obligatoria.",
             "", "| Cambio | Total |", "|---|---:|"]
    lines.extend(f"| {key} | {value} |" for key, value in report["counts"].items())
    lines.extend(["", "## Hallazgos a revisar", ""])
    lines.extend(f"- {row['triage']} · {row['change']} · {row['module']} · {row['finding_id']}"
                 for row in report["findings"] if row["change"] != "unchanged")
    write_markdown(out / "choa-findings-delta.md", lines)
    return report

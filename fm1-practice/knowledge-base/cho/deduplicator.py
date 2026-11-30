"""Consolidate identities while keeping evidence and destination provenance."""
from collections import defaultdict

from .router import destinations


def norm(value):
    return " ".join(value.casefold().split())


def precedence(record):
    return ({"seed": 0, "research": 1, "original": 2}[record["quality"]],
            record["date"], record["batch"])


def semantic(record):
    metadata = {"batch", "date", "quality", "targets", "integration_status"}
    return {key: value for key, value in record.items() if key not in metadata}


def consolidate(groups, conflicts, duplicates, kind):
    rows = []
    for identity, candidates in groups.items():
        selected = max(candidates, key=precedence)
        accepted = semantic(selected)
        identical = []
        for candidate in candidates:
            if candidate is selected:
                identical.append(candidate)
                continue
            alternative = semantic(candidate)
            fields = sorted(key for key in accepted.keys() | alternative.keys()
                            if key not in accepted or key not in alternative
                            or accepted[key] != alternative[key])
            if not fields:
                identical.append(candidate)
                duplicates.append({"kind": "exact", "identity": list(identity),
                                   "batches": [selected["batch"], candidate["batch"]]})
                continue
            conflicts.append({
                "kind": kind, "identity": list(identity), "fields": fields,
                "selected_batch": selected["batch"], "selected_quality": selected["quality"],
                "rejected_batch": candidate["batch"], "rejected_quality": candidate["quality"],
                "resolution": "automatic_precedence; review required",
                "affected_targets": sorted(set(destinations(selected["targets"])) |
                                           set(destinations(candidate["targets"]))),
                "selected_record": selected, "rejected_record": candidate,
            })
        targets = selected["targets"]
        if len(identical) == len(candidates) and len(candidates) > 1:
            targets = sorted({target for row in identical for target in row["targets"]})
        states = {}
        rank = {"blocked": 0, "pending": 1, "prepared": 2, "integrated": 3}
        for target in destinations(targets):
            states[target] = min((row["integration_status"].get(target, "pending")
                                  for row in candidates if target in destinations(row["targets"])),
                                 key=rank.__getitem__)
        rows.append({**selected, "targets": targets, "integration_status": states})
    return rows


def source_candidates(records):
    groups = defaultdict(list)
    for row in records:
        references = {row.get("url") or row.get("src")}
        references.update(item["reference"] for item in row["evidence"])
        for reference in sorted(ref for ref in references if ref):
            groups[reference].append(row)
    candidates = []
    for ref, rows in sorted(groups.items()):
        if len(rows) >= 2:
            candidates.append({"kind": "shared_source", "reference": ref, "records": [
                {"module": row["module"], "batch": row["batch"],
                 "name": row.get("name", row.get("firmware")), "goal": row.get("goal")}
                for row in rows]})
    goals = defaultdict(list)
    for row in records:
        if row.get("goal"):
            goals[(row["module"], norm(row["goal"]))].append(row)
    for (module, goal), rows in sorted(goals.items()):
        if len({norm(row["firmware"]) for row in rows}) > 1:
            candidates.append({"kind": "equivalent_objective", "module": module, "goal": goal,
                               "records": [{"batch": row["batch"], "firmware": row["firmware"]}
                                           for row in rows]})
    return candidates

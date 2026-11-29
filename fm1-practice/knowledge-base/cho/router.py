"""Resolve explicit destinations and maintain the legacy PRACTICE alias."""
from collections import defaultdict

from .registry import SHARED

SECTIONS = ("tutorials", "catalogue", "extra_leads")


def destinations(targets):
    expanded = set(targets)
    if "shared" in expanded:
        expanded.remove("shared")
        expanded.update(SHARED)
    return sorted(expanded)


def module_counts(data):
    modules = defaultdict(lambda: {"records": 0, "targets": set()})
    for section in SECTIONS:
        for row in data[section]:
            modules[row["module"]]["records"] += 1
            modules[row["module"]]["targets"].update(row["targets"])
    return {name: {"records": info["records"], "targets": sorted(info["targets"])}
            for name, info in sorted(modules.items())}


def app_index(data, app):
    result = {**data, "app": app, "conflicts": [
        conflict for conflict in data.get("conflicts", [])
        if app in conflict.get("affected_targets", (app,))
    ]}
    for section in SECTIONS:
        result[section] = [row for row in data[section] if app in destinations(row["targets"])]
    if app in SHARED:
        # Existing consumers accept only the schema v2 destination vocabulary.
        compatible = SHARED | {"shared"}
        for section in SECTIONS:
            result[section] = [
                {**row, "targets": [target for target in row["targets"] if target in compatible],
                 "integration_status": {key: value for key, value in row.get("integration_status", {}).items()
                                        if key in SHARED}}
                if any(target not in compatible for target in row["targets"]) else row
                for row in result[section]
            ]
    result["modules"] = module_counts(result)
    return result

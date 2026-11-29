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
    result = {**data, "app": app}
    for section in SECTIONS:
        result[section] = [row for row in data[section] if app in destinations(row["targets"])]
    result["modules"] = module_counts(result)
    return result

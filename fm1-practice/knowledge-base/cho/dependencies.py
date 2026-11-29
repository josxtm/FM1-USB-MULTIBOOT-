"""Audit module and record relationships, including nonblocking research."""
from .router import SECTIONS
from .validator import relations


def audit_dependencies(registry, data):
    modules = registry["modules"]
    edges = []
    for name, config in sorted(modules.items()):
        edges.extend({"source": name, **edge} for edge in relations(config["dependencies"], name))
    for section in SECTIONS:
        for row in data[section]:
            edges.extend({"source": row["module"], "batch": row["batch"], **edge}
                         for edge in relations(row["dependencies"], row["module"]))
    missing = [edge for edge in edges if edge["module"] not in modules]
    graph = {name: set() for name in modules}
    for edge in edges:
        if edge["kind"] in {"required", "integration"} and edge["module"] in modules:
            graph[edge["source"]].add(edge["module"])
    # Remove modules with no prerequisites. The residue contains cycles and their dependants.
    remaining = {name: set(values) for name, values in graph.items()}
    while remaining:
        ready = {name for name, values in remaining.items() if not values}
        if not ready:
            break
        remaining = {name: values - ready for name, values in remaining.items() if name not in ready}
    cycles = []
    for name, values in sorted(remaining.items()):
        visited = set()
        todo = list(values)
        while todo:
            next_module = todo.pop()
            if next_module not in visited:
                visited.add(next_module)
                todo.extend(remaining[next_module] - visited)
        if name in visited:
            cycles.append(name)
    available = {row["module"] for section in SECTIONS for row in data[section]
                 if row.get("targets") and row.get("verification_status") != "blocked"}
    blocked = set(remaining)
    for edge in edges:
        if edge["kind"] in {"required", "integration"} and edge["module"] not in available:
            blocked.add(edge["source"])
    previous = set()
    while previous != blocked:
        previous = set(blocked)
        blocked.update(name for name, values in graph.items() if values & previous)
    return {"schema": 1, "edges": edges, "missing": missing, "cycle_modules": cycles,
            "blocked_modules": sorted(blocked)}

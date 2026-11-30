"""Validate persistent coordination and derive project event histories."""
import datetime as dt
from collections import defaultdict

from .registry import identifier, read_json, require
from .validator import change_reference, choice, istext, validate_evidence, INTEGRATION

TRANSITIONS = {
    "pending": {"accepted", "cancelled"},
    "accepted": {"in_progress", "blocked", "cancelled"},
    "in_progress": {"blocked", "answered", "cancelled"},
    "blocked": {"in_progress", "cancelled"},
    "answered": {"validated", "in_progress"},
    "validated": {"closed", "in_progress"},
    "closed": set(), "cancelled": set(),
}
EVENTS = {
    "located": None, "documented": "documentation", "source_inspected": "source_code",
    "hypothesis": "hypothesis", "prepared": None, "integrated": None,
    "software_test": "software_test", "physical_external": "physical_external",
    "physical_own": "physical_own",
}


def timestamp(value):
    require(istext(value), "Falta fecha UTC")
    stamp = dt.datetime.fromisoformat(value)
    require(stamp.utcoffset() == dt.timedelta(0), "La fecha debe expresarse en UTC")
    return stamp


def strings(record, field, test=istext, nonempty=False):
    values = record.get(field)
    require(isinstance(values, list) and (values or not nonempty)
            and all(test(value) for value in values) and len(values) == len(set(values)), field)
    return values


def records(root, folder, key):
    result = {}
    for path in sorted((root / folder).glob("*.json")):
        try:
            row = read_json(path)
            require(isinstance(row, dict) and identifier(row.get(key)), f"Falta {key}")
            require(row[key] not in result, f"{key} duplicado: {row[key]}")
            result[row[key]] = row
        except ValueError as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
    return result


def request_history(row):
    state = "pending"
    previous = timestamp(row.get("created_at"))
    history = row.get("transitions", [])
    require(isinstance(history, list), "transitions")
    for event in history:
        require(isinstance(event, dict) and choice(event.get("status"), TRANSITIONS[state]),
                f"Transición inválida desde {state}")
        current = timestamp(event.get("at"))
        require(current > previous, "Las transiciones deben estar en orden cronológico")
        state, previous = event["status"], current
    require(row.get("status") == state, "El estado no coincide con su historial")
    return state


def audit_coordination(root, projects, modules, batches):
    requests = records(root, "requests", "request_id")
    responses = records(root, "responses", "response_id")
    events = records(root, "integrations", "event_id")
    tasks = records(root, "tasks", "task_id")
    project = lambda value: identifier(value) and value in projects
    module = lambda value: isinstance(value, str) and value in modules
    batch = lambda value: istext(value) and value in batches
    linked = defaultdict(list)
    for key, row in requests.items():
        try:
            require(project(row.get("origin_project")) and project(row.get("destination_project"))
                    and row["origin_project"] != row["destination_project"], "Proyectos de solicitud")
            require(module(row.get("module")) and istext(row.get("objective")), "Módulo u objetivo")
            require(choice(row.get("priority"), ("low", "normal", "high", "urgent")), "priority")
            strings(row, "dependencies", lambda value: identifier(value) and value in requests)
            strings(row, "related_batches", batch)
            strings(row, "related_pull_requests", lambda value: change_reference(value) and "/pull/" in value)
            strings(row, "acceptance_criteria", nonempty=True)
            request_history(row)
        except ValueError as exc:
            raise ValueError(f"Solicitud {key}: {exc}") from exc
    remaining = {key: set(row["dependencies"]) for key, row in requests.items()}
    while remaining:
        ready = {key for key, deps in remaining.items() if not deps}
        require(bool(ready), f"Dependencias circulares de solicitudes: {', '.join(sorted(remaining))}")
        remaining = {key: deps - ready for key, deps in remaining.items() if key not in ready}
    for key, row in responses.items():
        try:
            request_id = row.get("request_id")
            require(identifier(request_id) and request_id in requests, "Solicitud inexistente")
            require(row.get("source_project") == requests[request_id]["destination_project"], "source_project")
            strings(row, "findings", nonempty=True)
            require(istext(row.get("limitations")), "limitations")
            strings(row, "resulting_batches", batch)
            require(choice(row.get("integration_status"), INTEGRATION), "integration_status")
            validate_evidence(row.get("evidence"), key)
            require(bool(row["evidence"]) and change_reference(row.get("reference")), "Evidencia y referencia")
            if row["integration_status"] == "integrated":
                require(any(e.get("project") == requests[request_id]["origin_project"]
                            and e.get("module") == requests[request_id]["module"]
                            and e.get("kind") == "integrated" and e.get("reference") == row["reference"]
                            for e in events.values()), "Respuesta integrada sin evento asociado")
            linked[request_id].append(key)
        except ValueError as exc:
            raise ValueError(f"Respuesta {key}: {exc}") from exc
    for key, row in requests.items():
        if row["status"] in {"answered", "validated", "closed"}:
            require(bool(linked[key]), f"Solicitud {key} sin respuesta")
    by_project = defaultdict(list)
    identities = set()
    for key, row in events.items():
        owner, area, kind = row.get("project"), row.get("module"), row.get("kind")
        require(project(owner) and module(area) and choice(kind, EVENTS)
                and istext(row.get("version")), f"Evento {key}: proyecto, módulo, tipo o versión")
        timestamp(row.get("created_at"))
        require(change_reference(row.get("reference")), f"Evento {key}: referencia a commit o PR")
        validate_evidence(row.get("evidence"), key)
        require(bool(row["evidence"]) and (EVENTS[kind] is None or
                any(item["kind"] == EVENTS[kind] for item in row["evidence"])),
                f"Evento {key}: evidencia incoherente con {kind}")
        if kind == "integrated":
            require(any(item["kind"] in {"source_code", "software_test"}
                        and item["reference"] == row["reference"] for item in row["evidence"]),
                    f"Evento {key}: falta evidencia del cambio que incorpora la integración")
        identity = (owner, area, kind, row["version"], row["reference"])
        require(identity not in identities, f"Evento semánticamente duplicado: {key}")
        identities.add(identity)
        by_project[owner].append(row)
    task_findings = set()
    for key, row in tasks.items():
        require(identifier(row.get("request_id")) and row["request_id"] in requests
                and project(row.get("project")) and istext(row.get("objective"))
                and choice(row.get("status"), {"pending", "in_progress", "blocked", "done", "cancelled"}),
                f"Tarea inválida: {key}")
        if "finding_id" in row:
            finding = row["finding_id"]
            require(identifier(finding) and finding.startswith("choa-")
                    and finding not in task_findings, f"Hallazgo de tarea inválido o duplicado: {key}")
            task_findings.add(finding)
    similar = defaultdict(list)
    for key, row in requests.items():
        similar[row["module"]].append(key)
    tickets = [{
        **row, "response_ids": linked[key], "available_batches": sorted(
            name for name, info in batches.items() if row["module"] in info["modules"]),
        "blocked_by": [dep for dep in row["dependencies"]
                       if requests[dep]["status"] not in {"validated", "closed"}],
    } for key, row in requests.items()]
    report = {"schema": 1, "requests": tickets, "responses": list(responses.values()),
              "tasks": list(tasks.values()), "research_candidates": [
                  {"module": area, "requests": keys} for area, keys in sorted(similar.items())
                  if len(keys) > 1]}
    state = {"schema": 1, "projects": {
        key: sorted(by_project[key], key=lambda event: (timestamp(event["created_at"]), event["event_id"]))
        for key in sorted(projects)}}
    return report, state

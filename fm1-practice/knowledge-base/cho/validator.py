"""Validation shared by the build, the auditor and coordination records."""
from urllib.parse import urlparse

from .registry import module_id, require
from .router import destinations

VERIFICATION = {"confirmed", "hypothesis", "pending", "unverified", "blocked"}
INTEGRATION = {"pending", "prepared", "integrated", "blocked"}
RELATIONS = {"required", "optional", "research", "integration"}
EVIDENCE = {
    "manual", "video", "physical_test", "observation", "other",
    "documentation", "source_code", "hypothesis", "software_test",
    "physical_external", "physical_own",
}


def istext(value):
    return isinstance(value, str) and bool(value.strip())


def url(value):
    try:
        parsed = urlparse(value) if istext(value) else None
        return bool(parsed and parsed.scheme in ("http", "https") and parsed.hostname)
    except ValueError:
        return False


def choice(value, options):
    return isinstance(value, str) and value in options


def validate_targets(targets, allowed, label):
    require(isinstance(targets, list) and all(choice(t, allowed) for t in targets),
            f"{label}: targets inválidos")
    require(len(targets) == len(set(targets)), f"{label}: destino duplicado")


def validate_evidence(evidence, label, legacy=False):
    require(isinstance(evidence, list), f"{label}: evidence debe ser lista")
    for item in evidence:
        require(isinstance(item, dict) and choice(item.get("kind"), EVIDENCE)
                and istext(item.get("reference")), f"{label}: evidencia inválida")
        kind = item["kind"]
        if kind == "physical_test":
            require(legacy, f"{label}: declarar physical_external o physical_own")
        if kind in {"physical_external", "physical_own"}:
            require(url(item["reference"]) and all(istext(item.get(k)) for k in
                    ("performed_by", "hardware", "firmware", "result")),
                    f"{label}: evidencia física incompleta")


def relations(items, label):
    require(isinstance(items, list), f"{label}: dependencies debe ser lista")
    result = []
    for item in items:
        edge = {"module": item, "kind": "required"} if isinstance(item, str) else item
        require(isinstance(edge, dict) and set(edge) == {"module", "kind"}
                and module_id(edge["module"]) and choice(edge["kind"], RELATIONS),
                f"{label}: dependencia inválida")
        require(edge not in result, f"{label}: dependencia duplicada")
        result.append(edge)
    return result


def change_reference(value):
    if not url(value):
        return False
    from .registry import SHA, matches
    parsed = urlparse(value)
    parts = parsed.path.strip("/").split("/")
    return parsed.netloc == "github.com" and len(parts) == 4 and (
        (parts[2] == "commit" and matches(SHA, parts[3])) or
        (parts[2] == "pull" and parts[3].isascii() and parts[3].isdecimal()
         and len(parts[3]) <= 12 and int(parts[3]) > 0))


def check_record(record, default, label, targets, modules, legacy=False):
    module = record.get("module", default)
    require(module_id(module) and module in modules, f"{label}: módulo desconocido: {module}")
    selected = record.get("targets", [])
    validate_targets(selected, targets | {"shared"}, label)
    status = record.get("verification_status", "unverified")
    require(choice(status, VERIFICATION), f"{label}: verification_status inválido")
    evidence = record.get("evidence", [])
    validate_evidence(evidence, label, legacy)
    require(status != "confirmed" or any(item["kind"] != "hypothesis" for item in evidence),
            f"{label}: confirmed requiere evidencia")
    relations(record.get("dependencies", []), label)
    integration = record.get("integration_status", {})
    require(isinstance(integration, dict) and all(key in targets and choice(value, INTEGRATION)
            for key, value in integration.items()), f"{label}: integration_status inválido")
    if "targets" in record:
        require(set(integration) <= set(destinations(selected)), f"{label}: integración sin destino")
    if "integrated" in integration.values():
        require(change_reference(record.get("integration_reference")),
                f"{label}: integrated requiere commit o PR de referencia")
    return module, selected

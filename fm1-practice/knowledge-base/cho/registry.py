"""Technical registry and reproducible Git references."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9_-]{0,79}")
MODULE = re.compile(r"[a-z0-9][a-z0-9_-]*(?:\.[a-z0-9][a-z0-9_-]*)*")
SHA = re.compile(r"[0-9a-f]{40}")
SHARED = frozenset(("practice", "analyzer"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def matches(pattern, value):
    return isinstance(value, str) and bool(pattern.fullmatch(value))


def identifier(value):
    return matches(IDENTIFIER, value)


def module_id(value):
    return matches(MODULE, value) and len(value) <= 80


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def git_json(revision, path):
    require(matches(SHA, revision), "Se requiere un SHA completo")
    result = subprocess.run(["git", "show", f"{revision}:{path}"], cwd=ROOT,
                            capture_output=True, text=True, encoding="utf-8")
    require(result.returncode == 0, f"No se encuentra {revision}:{path} en Git")
    return json.loads(result.stdout.lstrip("\ufeff"))


def load_registry(root=ROOT):
    projects = read_json(root / "project-registry.json")
    modules = read_json(root / "module-registry.json")
    for data in (projects, modules):
        require(isinstance(data, dict) and type(data.get("schema")) is int
                and data["schema"] == 1, "Esquema de registro")
    require(set(projects) == {"schema", "main_commit", "projects", "external_batches"},
            "Campos del registro técnico")
    require(matches(SHA, projects.get("main_commit")), "main_commit inválido")
    entries = projects.get("projects")
    require(isinstance(entries, dict), "projects")
    for name, entry in entries.items():
        require(identifier(name) and isinstance(entry, dict), f"Proyecto inválido: {name}")
        require(set(entry) == {"kind", "index", "capabilities"}, f"Campos técnicos: {name}")
        require(entry["kind"] in ("project", "service") and type(entry["index"]) is bool,
                f"Configuración técnica: {name}")
        require(not entry["index"] or name not in {"shared", "all", "knowledge"},
                f"Destino reservado: {name}")
        require(isinstance(entry["capabilities"], list)
                and all(identifier(x) for x in entry["capabilities"])
                and len(set(entry["capabilities"])) == len(entry["capabilities"]),
                f"Capacidades inválidas: {name}")
    require(SHARED <= set(index_targets(projects)), "Faltan los índices compatibles")
    external = projects["external_batches"]
    require(isinstance(external, dict), "external_batches")
    for batch, source in external.items():
        require(Path(batch).name == batch and batch.endswith(".json")
                and isinstance(source, dict) and set(source) == {"commit", "pull_request", "sha256"}
                and matches(re.compile(r"[0-9a-f]{64}"), source["sha256"])
                and matches(SHA, source["commit"]) and type(source["pull_request"]) is int
                and source["pull_request"] > 0, f"Lote externo inválido: {batch}")
    entries = modules.get("modules")
    require(isinstance(entries, dict), "modules")
    for name, entry in entries.items():
        require(module_id(name) and isinstance(entry, dict)
                and set(entry) == {"projects", "dependencies"}, f"Módulo inválido: {name}")
        require(isinstance(entry["projects"], list) and entry["projects"]
                and all(identifier(key) and key in projects["projects"] for key in entry["projects"]),
                f"Proyectos de módulo inválidos: {name}")
    return projects, modules


def index_targets(projects):
    return tuple(sorted(key for key, entry in projects["projects"].items() if entry["index"]))


def validate_inventory(projects, inventory):
    require(isinstance(inventory, dict) and inventory.get("schema_version") == 1
            and isinstance(inventory.get("projects"), list), "Esquema PROJECTS.json")
    entries = {}
    for row in inventory["projects"]:
        require(isinstance(row, dict) and identifier(row.get("id")), "Identidad en PROJECTS.json")
        require(row["id"] not in entries, f"Identidad duplicada: {row['id']}")
        require(isinstance(row.get("name"), str) and row["name"].strip()
                and (row.get("branch") is None or isinstance(row["branch"], str))
                and (row.get("entry") is None or isinstance(row["entry"], str)),
                f"Identidad incompleta: {row['id']}")
        entries[row["id"]] = row
    missing = sorted(set(projects["projects"]) - entries.keys())
    require(not missing, f"Identidades ausentes de PROJECTS.json: {', '.join(missing)}")
    return entries


def audit_branches(inventory, refs):
    branches = set()
    for line in refs.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].startswith("refs/heads/"):
            branches.add(parts[1].removeprefix("refs/heads/"))
    require(bool(branches), "Inventario de ramas vacío")
    return {
        "missing_project_branches": {key: row["branch"] for key, row in sorted(inventory.items())
                                     if row["branch"] and row["branch"] not in branches},
        "projects_without_branch": sorted(key for key, row in inventory.items() if not row["branch"]),
        "unassigned_branch_candidates": {
            key: sorted(branch for branch in branches
                        if re.search(rf"(?:^|[/_-]){re.escape(key)}(?:$|[/_-])", branch))
            for key, row in sorted(inventory.items()) if not row["branch"]
        },
    }

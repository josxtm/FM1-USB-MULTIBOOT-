#!/usr/bin/env python3
"""Validate sources, generated indexes, coordination and packaging for CHO."""
import argparse
import os
import zipfile
from pathlib import Path

from build import compile_batches, validate
from cho.coordinator import audit_coordination
from cho.dependencies import audit_dependencies
from cho.registry import (
    ROOT, audit_branches, git_json, index_targets, load_registry, read_json, require,
    validate_inventory,
)
from cho.handoff import build_handoff, publish_handoff
from cho.delta import publish_delta
from cho.task_queue import publish_queue
from cho.index_fingerprints import publish_manifest
from cho.source_inventory import publish_inventory
from cho.integrations import integrated_claims, verify_integrations
from cho.reporter import project_state, write_json, write_markdown
from cho.router import SECTIONS, app_index, destinations


def build_inputs():
    registry = load_registry()
    projects, modules = registry
    manifest = git_json(projects["main_commit"], "PROJECTS.json")
    inventory = validate_inventory(projects, manifest)
    diagnostics = {"repository": manifest.get("repository")}
    data = compile_batches((ROOT / "batches").glob("*.json"), registry=registry,
                           diagnostics=diagnostics)
    sources = {}
    for batch in data["batches"]:
        sources[batch["batch"]] = {"modules": set()}
    for section in SECTIONS:
        for row in diagnostics["inputs"][section]:
            sources[row["batch"]]["modules"].add(row["module"])
    for name, reference in projects["external_batches"].items():
        if name in sources:
            sources[name].update(reference, local=True)
            continue
        batch = git_json(reference["commit"], f"fm1-practice/knowledge-base/batches/{name}")
        validate(batch, registry, legacy_evidence=True)
        records = [*batch["tutorials"].values(), *batch["catalogue"], *batch["extra_leads"]]
        require(all(isinstance(row, dict) and row.get("module") and row.get("targets")
                    for row in records), f"Lote externo sin módulo y destino explícitos: {name}")
        sources[name] = {"modules": {row["module"] for row in records}, **reference, "local": False}
    dependencies = audit_dependencies(modules, diagnostics["inputs"])
    coordination, state = audit_coordination(ROOT / "coordination", projects["projects"],
                                             modules["modules"], sources)
    coordination["external_batches"] = {
        name: {**info, "modules": sorted(info["modules"])}
        for name, info in sorted(sources.items()) if "commit" in info
    }
    return registry, inventory, data, diagnostics, dependencies, coordination, state


def same_index(path, expected):
    try:
        return read_json(path) == expected
    except ValueError:
        return False


def verify_zip(out, version, targets):
    prefix = f"FM1-PRACTICE-KNOWLEDGE-v{version}"
    expected = {"all-index.json", "knowledge-index.json", "conflict-report.json",
                "conflict-report.md", prefix + ".html",
                *(f"{target}-index.json" for target in targets)}
    with zipfile.ZipFile(out / (prefix + ".zip")) as archive:
        require(sorted(archive.namelist()) == sorted(expected), "ZIP: miembros incorrectos")
        require(archive.testzip() is None, "ZIP: CRC incorrecto")
        for name in sorted(expected):
            require(archive.read(name) == (out / name).read_bytes(), f"ZIP: bytes distintos para {name}")


def audit(out_dir, branch_refs=None, version=None, validate_only=False, previous_handoff=None):
    registry, inventory, data, diagnostics, dependencies, coordination, state = build_inputs()
    projects, _ = registry
    targets = index_targets(projects)
    errors, warnings = [], []
    if dependencies["missing"]:
        errors.append("Hay dependencias hacia módulos inexistentes.")
    if dependencies["cycle_modules"]:
        errors.append("Hay ciclos de dependencias de ejecución o integración.")
    if validate_only:
        require(not errors, " ".join(errors))
        print("Registros, contrato y coordinación validados.")
        return
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    integrations = verify_integrations(integrated_claims(diagnostics["inputs"], state),
                                       inventory, diagnostics["repository"])
    write_json(out / "integration-verification.json", integrations)
    for claim in integrations["claims"]:
        if claim["status"] != "verified":
            errors.append(f"Integración sin verificar ({claim['project']} · {claim['module']} · "
                          f"{claim['reference']}): {claim['reason']}")
    for name, expected in {
        "all-index.json": data, "knowledge-index.json": app_index(data, "practice"),
        **{f"{target}-index.json": app_index(data, target) for target in targets},
    }.items():
        if not same_index(out / name, expected):
            errors.append(f"{name} difiere de los registros y rutas declarados.")
    unassigned = []
    counts = {}
    pending = dict.fromkeys(targets, 0)
    for section in SECTIONS:
        rows = data[section]
        counts[section] = {"all": len(rows), **dict.fromkeys(targets, 0), "unassigned": 0}
        for row in rows:
            if not row["targets"]:
                counts[section]["unassigned"] += 1
                unassigned.append({"kind": section, "name": row.get("name", row.get("firmware")),
                                   "module": row["module"], "batch": row["batch"],
                                   "goal": row.get("goal"), "reason": "no_effective_target"})
            for target in destinations(row["targets"]):
                counts[section][target] += 1
                pending[target] += row["integration_status"][target] == "pending"
    if data["conflicts"]:
        warnings.append(f"{len(data['conflicts'])} conflictos de contenido requieren revisión.")
    if unassigned:
        warnings.append(f"{len(unassigned)} registros sin destino efectivo.")
    if dependencies["blocked_modules"]:
        warnings.append("Módulos pendientes de dependencias: " + ", ".join(dependencies["blocked_modules"]))
    branches = audit_branches(inventory, branch_refs.read_text()) if branch_refs else None
    if branches:
        if branches["missing_project_branches"]:
            errors.append("El inventario referencia ramas ausentes.")
        if any(branches["unassigned_branch_candidates"].values()):
            warnings.append("Hay proyectos sin rama asignada con candidatos en el repositorio.")
    if version:
        try:
            verify_zip(out, version, targets)
        except (ValueError, OSError, zipfile.BadZipFile) as exc:
            errors.append(str(exc))
    report = {
        "schema": 1, "agent": "FM1 Knowledge Synchronizer", "engine_version": 2,
        "status": "HEALTHY" if not errors and not warnings else "REVIEW_REQUIRED",
        "source_commit": os.environ.get("GITHUB_SHA", "local"),
        "source_ref": os.environ.get("GITHUB_REF_NAME", "local"),
        "inventory_commit": projects["main_commit"], "branch_audit": branches,
        "batch_count": len(data["batches"]), "module_count": len(data["modules"]),
        "record_counts": counts, "shared_record_count": sum(
            "shared" in row["targets"] for section in SECTIONS for row in data[section]),
        "integration_pending": pending, "conflict_count": len(data["conflicts"]),
        "unassigned_count": len(unassigned), "unassigned_records": unassigned,
        "unassigned_inputs": [
            {"kind": section, "module": row["module"], "batch": row["batch"],
             "name": row.get("name", row.get("firmware")), "goal": row.get("goal")}
            for section in SECTIONS for row in diagnostics["inputs"][section] if not row["targets"]
        ],
        "errors": errors, "warnings": warnings,
        "scope_note": "Auditoría de registros, rutas y referencias declaradas.",
    }
    write_json(out / "dependency-report.json", dependencies)
    write_json(out / "duplicate-report.json", {"schema": 1, "candidates": diagnostics["duplicates"]})
    write_json(out / "coordination-report.json", coordination)
    project_state(out, state)
    write_json(out / "sync-audit.json", report)
    handoff = build_handoff(report, data["conflicts"], dependencies, coordination)
    publish_handoff(out, handoff)
    previous = None
    if previous_handoff:
        try:
            previous = read_json(previous_handoff)
        except (ValueError, OSError):
            # Reject the optional baseline and let CHOA emit the full inventory.
            # Do not suppress errors from the current input or audit.
            previous = {"invalid_optional_baseline": True}
    publish_delta(out, handoff, previous)
    publish_queue(out, coordination, handoff)
    if not errors:
        publish_manifest(out, targets, report["source_commit"])
        publish_inventory(out, diagnostics["inputs"], report["source_commit"])
    columns = ["all", *targets, "unassigned"]
    lines = ["# Informe de sincronización FM1", "", f"Estado **{report['status']}**", "",
             f"Commit de origen `{report['source_commit']}` · Inventario `{projects['main_commit']}`", "",
             "| Sección | " + " | ".join(columns) + " |",
             "|---|" + "---:|" * len(columns)]
    lines.extend(f"| {section} | " + " | ".join(str(info[key]) for key in columns) + " |"
                 for section, info in counts.items())
    lines.extend(["", "## Validaciones", ""])
    lines.extend([f"- Error · {msg}" for msg in errors] + [f"- Revisar · {msg}" for msg in warnings])
    lines.extend(f"- Sin destino · {item['module']} · {item['name']} · {item['batch']}"
                 for item in unassigned)
    write_markdown(out / "sync-audit.md", lines)
    if path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(path, "a", encoding="utf-8") as stream:
            stream.write((out / "sync-audit.md").read_text(encoding="utf-8"))
    print(f"{report['status']} · {len(errors)} errores · {len(warnings)} avisos")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--branches", type=Path)
    parser.add_argument("--version")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--previous-handoff", type=Path,
                        help="Previous complete CHOA handoff for triage only")
    args = parser.parse_args()
    try:
        audit(args.out, args.branches, args.version, args.validate_only, args.previous_handoff)
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from None

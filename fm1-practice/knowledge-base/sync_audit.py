#!/usr/bin/env python3
"""Auditor determinista para el agente de sincronización de conocimientos FM1."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path

KINDS = ("tutorials", "catalogue", "extra_leads")
APPS = ("practice", "analyzer")
VALID_TARGETS = {"practice", "analyzer", "shared"}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def canonical(rows):
    return sorted(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)


def audit(out_dir):
    out_dir = Path(out_dir)
    all_index = load_json(out_dir / "all-index.json")
    practice = load_json(out_dir / "practice-index.json")
    analyzer = load_json(out_dir / "analyzer-index.json")
    errors, warnings = [], []

    if all_index.get("contract_version") != 2:
        errors.append("El índice global no declara contract_version 2.")
    for app, index in (("practice", practice), ("analyzer", analyzer)):
        if index.get("app") != app:
            errors.append(f"El índice de {app} no identifica correctamente su app.")
        if index.get("contract_version") != 2:
            errors.append(f"El índice de {app} no declara contract_version 2.")

    counts = {}
    unassigned = []
    pending = {app: 0 for app in APPS}
    shared = 0
    modules = set()

    for kind in KINDS:
        records = all_index.get(kind)
        if not isinstance(records, list):
            errors.append(f"all-index.json: {kind} no es una lista.")
            records = []
        counts[kind] = {"all": len(records), "practice": 0, "analyzer": 0, "unassigned": 0}
        for position, row in enumerate(records):
            label = f"{kind}[{position}]"
            if not isinstance(row, dict):
                errors.append(f"{label} no es un objeto.")
                continue
            targets = row.get("targets")
            if not isinstance(targets, list) or any(t not in VALID_TARGETS for t in targets):
                errors.append(f"{label} tiene targets no válidos.")
                continue
            modules.add(row.get("module", "(sin módulo)"))
            if not targets:
                counts[kind]["unassigned"] += 1
                unassigned.append({"kind": kind, "name": row.get("name", row.get("firmware", "")),
                                   "module": row.get("module", ""), "batch": row.get("batch", "")})
            if "shared" in targets:
                shared += 1
            for app in APPS:
                if app in targets or "shared" in targets:
                    counts[kind][app] += 1
                    if row.get("integration_status", {}).get(app, "pending") == "pending":
                        pending[app] += 1

        for app, index in (("practice", practice), ("analyzer", analyzer)):
            expected = [row for row in records
                        if app in row.get("targets", []) or "shared" in row.get("targets", [])]
            actual = index.get(kind)
            if not isinstance(actual, list) or canonical(actual) != canonical(expected):
                errors.append(f"{app}-index.json no coincide con los destinos declarados en {kind}.")

    conflicts = all_index.get("conflicts", [])
    if not isinstance(conflicts, list):
        errors.append("La lista global de conflictos no es válida.")
        conflicts = []
    if conflicts:
        warnings.append(f"{len(conflicts)} conflicto(s) de contenido requieren revisión.")
    if unassigned:
        warnings.append(f"{len(unassigned)} registro(s) siguen sin destino explícito.")

    report = {
        "schema": 1,
        "agent": "FM1 Knowledge Synchronizer",
        "status": "HEALTHY" if not errors and not warnings else "REVIEW_REQUIRED",
        "checked_at_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "source_commit": os.environ.get("GITHUB_SHA", "local"),
        "source_ref": os.environ.get("GITHUB_REF_NAME", "local"),
        "batch_count": len(all_index.get("batches", [])),
        "module_count": len(modules),
        "record_counts": counts,
        "shared_record_count": shared,
        "integration_pending": pending,
        "conflict_count": len(conflicts),
        "unassigned_count": len(unassigned),
        "unassigned_records": unassigned,
        "errors": errors,
        "warnings": warnings,
        "scope_note": "Auditoría documental y de enrutamiento; no certifica integración en APK ni pruebas físicas."
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "sync-audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Informe del agente sincronizador FM1", "",
        f"**Estado:** {report['status']}", "",
        f"- Commit: `{report['source_commit']}`",
        f"- Rama/evento: `{report['source_ref']}`",
        f"- Lotes: {report['batch_count']} · módulos: {report['module_count']}",
        f"- Conflictos: {report['conflict_count']} · sin destino: {report['unassigned_count']}",
        f"- Pendientes de integración: PRACTICE {pending['practice']} · ANALIZER {pending['analyzer']}",
        f"- Registros compartidos: {shared}", "",
        "| Sección | Total | PRACTICE | ANALIZER | Sin destino |",
        "|---|---:|---:|---:|---:|",
    ]
    for kind, value in counts.items():
        lines.append(f"| {kind} | {value['all']} | {value['practice']} | {value['analyzer']} | {value['unassigned']} |")
    lines += ["", "## Validaciones", ""]
    lines += [f"- ERROR: {item}" for item in errors] or ["- Sin errores de estructura ni de separación de índices."]
    lines += [f"- REVISAR: {item}" for item in warnings] or ["- Sin conflictos ni registros sin destino."]
    lines += ["", report["scope_note"], ""]
    markdown = "\n".join(lines)
    (out_dir / "sync-audit.md").write_text(markdown, encoding="utf-8")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as stream:
            stream.write(markdown + "\n")
    print(json.dumps({"status": report["status"], "errors": len(errors),
                      "warnings": len(warnings), "conflicts": len(conflicts),
                      "unassigned": len(unassigned)}, ensure_ascii=False))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    audit(args.out)

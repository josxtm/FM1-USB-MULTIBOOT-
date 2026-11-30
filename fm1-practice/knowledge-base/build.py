#!/usr/bin/env python3
"""Build compatible global and app-specific FM1 knowledge indexes."""
import argparse, datetime, hashlib, html, json, os, re, tempfile, zipfile
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

from cho.deduplicator import consolidate, norm, source_candidates
from cho.reporter import write_json, write_text
from cho.registry import ROOT, index_targets, load_registry, read_json, require
from cho.router import SECTIONS, app_index, destinations, module_counts
from cho.validator import check_record, istext, url, validate_targets

ROUTING_PATH = ROOT / "legacy-routing.json"


def check_module_targets(record, default_module, label, registry=None, legacy_evidence=False):
    projects, modules = registry or load_registry()
    return check_record(record, default_module, label, set(index_targets(projects)),
                        modules["modules"], legacy=legacy_evidence)


def normalize_record(record, default_module):
    row = dict(record)
    row["module"] = row.get("module", default_module)
    row["targets"] = row.get("targets", [])
    row.setdefault("verification_status", "unverified")
    row.setdefault("evidence", [])
    row.setdefault("dependencies", [])
    current = dict(row.get("integration_status", {}))
    for app in destinations(row["targets"]):
        current.setdefault(app, "pending")
    row["integration_status"] = current
    return row

def validate(b, registry=None, legacy_evidence=False):
    registry = registry or load_registry()
    require(isinstance(b, dict) and type(b.get("schema")) is int and b["schema"] == 1, "schema")
    for k in ("version", "date", "quality", "limitations"):
        require(istext(b.get(k)), k)
    require(isinstance(b.get("source_archive", {}), dict), "source_archive")
    digest = b.get("source_archive", {}).get("json_sha256")
    require(digest is None or isinstance(digest, str), "source_archive.json_sha256")
    datetime.date.fromisoformat(b["date"])
    require(b["quality"] in ("seed", "original", "research"), "quality")
    require(isinstance(b.get("tutorials"), dict), "tutorials")
    for name, t in b["tutorials"].items():
        require(istext(name) and isinstance(t, dict), "firmware")
        for k in ("ver", "typ", "goal", "warning"):
            require(istext(t.get(k)), name + " " + k)
        require(url(t.get("src")), name + " src")
        require(isinstance(t.get("steps"), list) and t["steps"] and all(map(istext, t["steps"])), name + " steps")
        check_module_targets(t, "firmware.tutorials", name, registry, legacy_evidence)
    require(isinstance(b.get("catalogue"), list), "catalogue")
    for row in b["catalogue"]:
        require(isinstance(row, dict), "catalogue record")
        for k in ("name", "version", "kind", "status"):
            require(istext(row.get(k)), "catalogue " + k)
        require(url(row.get("url")), "catalogue url")
        check_module_targets(row, "firmware.catalogue", row["name"], registry, legacy_evidence)
    require(isinstance(b.get("extra_leads"), list), "extra_leads")
    for row in b["extra_leads"]:
        if isinstance(row, list):
            require(len(row) == 3 and istext(row[0]) and url(row[1]) and istext(row[2]), "lead")
        else:
            require(isinstance(row, dict), "lead")
            for k in ("name", "url", "status"):
                require(istext(row.get(k)), "lead " + k)
            require(url(row.get("url")), "lead url")
            check_module_targets(row, "documentation.leads", row["name"], registry, legacy_evidence)
    return b

def load(path, registry=None):
    try:
        registry = registry or load_registry()
        source = registry[0]["external_batches"].get(path.name)
        if source:
            raw = path.read_bytes()
            require(hashlib.sha256(raw).hexdigest() == source["sha256"],
                    "El lote existente difiere de su referencia publicada")
            return validate(json.loads(raw.decode("utf-8-sig")), registry, legacy_evidence=True)
        return validate(read_json(path), registry)
    except (ValueError, OSError) as exc:
        raise ValueError(f"{path.name}: {exc}") from exc

def load_legacy_routing(path=ROUTING_PATH, targets=None):
    if targets is None:
        targets = set(index_targets(load_registry()[0]))
    if not path.exists():
        require(path != ROUTING_PATH, f"Falta {path.name}")
        return {}
    data = read_json(path)
    require(isinstance(data, dict) and data.get("schema") == 1, "legacy routing schema")
    entries = data.get("routes")
    require(isinstance(entries, list), "legacy routing routes")
    routes = {}
    for item in entries:
        require(isinstance(item, dict), "legacy routing entry")
        batch, section = item.get("batch"), item.get("section")
        selected, rationale = item.get("targets"), item.get("rationale")
        require(istext(batch) and Path(batch).name == batch, "legacy routing batch")
        require(section in SECTIONS, "legacy routing section")
        validate_targets(selected, targets | {"shared"}, f"legacy routing {batch}/{section}")
        require(istext(rationale), "legacy routing rationale")
        key = (batch, section)
        require(key not in routes, "legacy routing duplicate")
        routes[key] = item
    return routes

def assign_targets(record, batch, batch_name, section, routes):
    row = dict(record)
    if "targets" not in row:
        if "targets" in batch:
            row["targets"] = batch["targets"]
        elif isinstance(batch.get("module"), dict) and "targets" in batch["module"]:
            row["targets"] = batch["module"]["targets"]
        else:
            route = routes.get((batch_name, section))
            row["targets"] = route["targets"] if route else []
    return row

def lead_record(row):
    if isinstance(row, list):
        name, link, status = row
        return {"name": name, "url": link, "status": status}
    return dict(row)

def compile_batches(paths, routing_path=ROUTING_PATH, registry=None, diagnostics=None):
    registry = registry or load_registry()
    projects, modules = registry
    allowed = set(index_targets(projects))
    batches = [(path, load(path, registry)) for path in sorted(paths)]
    routes = load_legacy_routing(routing_path, allowed)
    require(bool(batches), "no batches")
    by_name = {path.name: batch for path, batch in batches}
    require(len(by_name) == len(batches), "Nombres de lote duplicados")
    for batch, section in routes:
        require(batch in by_name and bool(by_name[batch].get(section)),
                f"Ruta heredada sin registros: {batch}/{section}")
    groups = {section: defaultdict(list) for section in SECTIONS}
    defaults = dict(zip(SECTIONS, ("firmware.tutorials", "firmware.catalogue", "documentation.leads")))
    archive_hash = lambda batch: batch.get("source_archive", {}).get("json_sha256")
    originals = {(archive_hash(b), norm(name)) for _, b in batches if b["quality"] == "original"
                 and archive_hash(b) for name in b["tutorials"]}
    conflicts, manifest, duplicates, inputs = [], [], [], {section: [] for section in SECTIONS}
    for path, batch in sorted(batches, key=lambda x: (x[1]["quality"] == "seed", x[1]["date"], x[0].name)):
        manifest.append({"batch": path.name, "date": batch["date"], "version": batch["version"],
                         "quality": batch["quality"], "limitations": batch["limitations"]})
        sections = {"tutorials": [{**row, "firmware": name} for name, row in batch["tutorials"].items()],
                    "catalogue": batch["catalogue"], "extra_leads": list(map(lead_record, batch["extra_leads"]))}
        for section, records in sections.items():
            for raw in records:
                record = assign_targets(raw, batch, path.name, section, routes)
                check_record(record, defaults[section], f"{path.name}/{section}", allowed, modules["modules"],
                             legacy=path.name in projects["external_batches"])
                row = normalize_record(record, defaults[section])
                row.update(batch=path.name, quality=batch["quality"], date=batch["date"])
                inputs[section].append(row)
                if section == "tutorials":
                    name = norm(row["firmware"])
                    if batch["quality"] == "seed" and (archive_hash(batch), name) in originals:
                        duplicates.append({"kind": "same_archive", "batch": path.name, "firmware": row["firmware"]})
                        continue
                    identity = (row["module"], name, norm(row["goal"]))
                else:
                    identity = (row["module"], norm(row["name"]))
                    if section == "extra_leads":
                        identity += (row["url"],)
                groups[section][identity].append(row)
    result = {"schema": 1, "contract_version": 2}
    for section, kind in zip(SECTIONS, ("tutorial", "catalogue", "lead")):
        result[section] = consolidate(dict(sorted(groups[section].items())), conflicts, duplicates, kind)
    result.update(conflicts=[{key: value for key, value in item.items()
                              if key not in {"selected_record", "rejected_record"}}
                             for item in conflicts], batches=manifest,
                  routing_manifest={"file": routing_path.name, "entries": len(routes)})
    result["modules"] = module_counts(result)
    if diagnostics is not None:
        diagnostics["conflicts"] = conflicts
        diagnostics["duplicates"] = duplicates + source_candidates(
            [row for rows in inputs.values() for row in rows])
        diagnostics["inputs"] = inputs
    return result


def render(data, version):
    esc = lambda value: html.escape(str(value), quote=True)
    parts = ['<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>FM1 PRACTICE - Conocimiento</title><style>body{font:16px system-ui;background:#101717;color:#e8eeee;margin:auto;max-width:1100px;padding:18px}a{color:#70ded0}details,section{border:1px solid #344646;padding:12px;margin:10px 0;border-radius:8px}summary{cursor:pointer;font-weight:bold;color:#83e2d3}small{color:#adc0bd}input{font:inherit;width:95%;padding:10px}li{margin:7px 0}p{line-height:1.5}</style><h1>FM1 PRACTICE !! · Base modular v'+esc(version)+'</h1><p>Módulo PRACTICE · '+str(len(data["tutorials"]))+' tutoriales · '+str(len(data["catalogue"]))+' fichas · '+str(len(data["extra_leads"]))+' referencias</p><label>Buscar <input id="q" type="search" placeholder="Firmware o palabra"></label><h2>Tutoriales por firmware</h2>']
    for tutorial in data["tutorials"]:
        parts.append('<details data-search><summary>'+esc(tutorial["firmware"])+' — '+esc(tutorial["goal"])+'</summary><p><small>'+esc(tutorial["ver"])+' · '+esc(tutorial["typ"])+' · '+esc(tutorial["quality"])+' · '+esc(tutorial["date"])+'</small></p>')
        if tutorial.get("summary"):
            parts.append('<p>'+esc(tutorial["summary"])+'</p>')
        parts.append('<ol>'+''.join('<li>'+esc(step)+'</li>' for step in tutorial["steps"])+'</ol>')
        if tutorial.get("result"):
            parts.append('<p>Resultado: '+esc(tutorial["result"])+'</p>')
        parts.append('<p>Precaución: '+esc(tutorial["warning"])+'</p><p><a href="'+esc(tutorial["src"])+'">Fuente original</a></p></details>')
    parts.append('<h2>Catálogo</h2>')
    for row in data["catalogue"]:
        parts.append('<section data-search><b>'+esc(row["name"])+'</b> · '+esc(row["version"])+' · '+esc(row["kind"])+' · '+esc(row["status"])+' · <a href="'+esc(row["url"])+'">Fuente</a></section>')
    parts.append('<h2>Referencias pendientes</h2>')
    for row in data["extra_leads"]:
        parts.append('<section data-search>'+esc(row["name"])+' · <a href="'+esc(row["url"])+'">Referencia</a> · '+esc(row["status"])+'</section>')
    parts.append('<h2>Trazabilidad y limitaciones</h2>')
    for batch in data["batches"]:
        parts.append('<p>'+esc(batch["batch"])+': '+esc(batch["limitations"])+'</p>')
    parts.append('<p>Conflictos: '+str(len(data["conflicts"]))+'</p><script>document.getElementById("q").addEventListener("input",function(){let q=this.value.toLowerCase();document.querySelectorAll("[data-search]").forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(q))})</script></html>')
    return "".join(parts)

def publish_zip(zip_path, paths):
    """Check all bytes before replacing a previous local package."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=zip_path.parent, prefix=".fm1-zip-", delete=False) as stream:
            temporary = Path(stream.name)
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in paths:
                archive.writestr(zipfile.ZipInfo(path.name), path.read_bytes(), zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(temporary) as archive:
            require(archive.testzip() is None, "ZIP CRC")
            require(archive.namelist() == [path.name for path in paths], "ZIP inventory")
            for path in paths:
                require(archive.read(path.name) == path.read_bytes(), "ZIP contents changed")
        if zip_path.exists() and zip_path.read_bytes() == temporary.read_bytes():
            return False
        os.replace(temporary, zip_path)
        return True
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    require(bool(re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z._-]{0,63}", args.version)), "unsafe version")
    registry = load_registry()
    diagnostics = {}
    all_data = compile_batches((ROOT / "batches").glob("*.json"), registry=registry,
                               diagnostics=diagnostics)
    practice = app_index(all_data, "practice")
    args.out.mkdir(parents=True, exist_ok=True)
    names = {
        "knowledge-index.json": practice,
        **{f"{app}-index.json": app_index(all_data, app) for app in index_targets(registry[0])},
        "all-index.json": all_data
    }
    paths = {}
    for filename, data in names.items():
        path = args.out / filename
        write_json(path, data)
        paths[filename] = path
    report = {
        "schema": 1, "contract_version": 2, "conflict_count": len(all_data["conflicts"]),
        "conflicts": diagnostics["conflicts"],
        "note": "Automatic selection follows quality, date and batch name. Review conflicts before importing."
    }
    report_json = args.out / "conflict-report.json"
    write_json(report_json, report)
    report_md = args.out / "conflict-report.md"
    lines = ["# Informe de conflictos", "", "Conflictos detectados: " + str(len(all_data["conflicts"])), "",
             "La selección automática prioriza original, después research y seed; dentro del nivel usa fecha y nombre de lote. Revisar antes de importar.", ""]
    for item in all_data["conflicts"]:
        lines += ["## " + item["kind"] + ": " + " / ".join(item["identity"]),
                  "- Campos distintos: " + ", ".join(item["fields"]),
                  "- Seleccionado: " + item["selected_batch"] + " (" + item["selected_quality"] + ")",
                  "- Alternativa: " + item["rejected_batch"] + " (" + item["rejected_quality"] + ")", ""]
    write_text(report_md, "\n".join(lines))
    html_path = args.out / ("FM1-PRACTICE-KNOWLEDGE-v" + args.version + ".html")
    write_text(html_path, render(practice, args.version))
    zip_path = args.out / ("FM1-PRACTICE-KNOWLEDGE-v" + args.version + ".zip")
    publish_zip(zip_path, [*paths.values(), report_json, report_md, html_path])
    print(json.dumps({
        "tutorials": len(all_data["tutorials"]), "practice_tutorials": len(practice["tutorials"]),
        "analyzer_tutorials": len(names["analyzer-index.json"]["tutorials"]), "catalogue": len(all_data["catalogue"]),
        "leads": len(all_data["extra_leads"]), "conflicts": len(all_data["conflicts"]),
        "zip": str(zip_path)
    }))

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from None

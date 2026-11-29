#!/usr/bin/env python3
"""Build compatible global and app-specific FM1 knowledge indexes."""
import argparse, datetime, html, json, re, zipfile
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
TARGETS = {"practice", "analyzer", "shared"}
VERIFICATION = {"confirmed", "hypothesis", "pending", "unverified", "blocked"}
INTEGRATION = {"pending", "prepared", "integrated", "blocked"}
MODULE_RE = re.compile(r"[a-z0-9][a-z0-9._-]{0,79}")
PROVENANCE_FIELDS = {"batch", "date", "quality"}
ROUTING_PATH = ROOT / "legacy-routing.json"
ROUTING_SECTIONS = {"tutorials", "catalogue", "extra_leads"}

def norm(s):
    return " ".join(s.casefold().split())

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def istext(v):
    return isinstance(v, str) and bool(v.strip())

def url(v):
    return istext(v) and urlparse(v).scheme in ("http", "https") and bool(urlparse(v).netloc)

def check_module_targets(record, default_module, label):
    module = record.get("module", default_module)
    require(istext(module) and bool(MODULE_RE.fullmatch(module)), label + " module")
    targets = record.get("targets", [])
    require(isinstance(targets, list), label + " targets")
    require(all(isinstance(t, str) and t in TARGETS for t in targets), label + " targets must be practice, analyzer or shared")
    require(len(set(targets)) == len(targets), label + " duplicate target")
    status = record.get("verification_status", "unverified")
    require(status in VERIFICATION, label + " verification_status")
    evidence = record.get("evidence", [])
    require(isinstance(evidence, list), label + " evidence")
    for item in evidence:
        require(isinstance(item, dict) and istext(item.get("kind")) and istext(item.get("reference")), label + " evidence item")
    dependencies = record.get("dependencies", [])
    require(isinstance(dependencies, list) and all(istext(x) and MODULE_RE.fullmatch(x) for x in dependencies), label + " dependencies")
    integration = record.get("integration_status", {})
    require(isinstance(integration, dict), label + " integration_status")
    require(all(k in ("practice", "analyzer") and v in INTEGRATION for k, v in integration.items()), label + " integration_status")
    return module, targets

def destinations(targets):
    out = set(targets) & {"practice", "analyzer"}
    if "shared" in targets:
        out.update(("practice", "analyzer"))
    return sorted(out)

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

def validate(b):
    require(isinstance(b, dict) and b.get("schema") == 1, "schema")
    for k in ("version", "date", "quality", "limitations"):
        require(istext(b.get(k)), k)
    datetime.date.fromisoformat(b["date"])
    require(b["quality"] in ("seed", "original", "research"), "quality")
    require(isinstance(b.get("tutorials"), dict), "tutorials")
    for name, t in b["tutorials"].items():
        require(istext(name) and isinstance(t, dict), "firmware")
        for k in ("ver", "typ", "goal", "warning"):
            require(istext(t.get(k)), name + " " + k)
        require(url(t.get("src")), name + " src")
        require(isinstance(t.get("steps"), list) and t["steps"] and all(map(istext, t["steps"])), name + " steps")
        check_module_targets(t, "firmware.tutorials", name)
    require(isinstance(b.get("catalogue"), list), "catalogue")
    for row in b["catalogue"]:
        require(isinstance(row, dict), "catalogue record")
        for k in ("name", "version", "kind", "status"):
            require(istext(row.get(k)), "catalogue " + k)
        require(url(row.get("url")), "catalogue url")
        check_module_targets(row, "firmware.catalogue", row["name"])
    require(isinstance(b.get("extra_leads"), list), "extra_leads")
    for row in b["extra_leads"]:
        if isinstance(row, list):
            require(len(row) == 3 and istext(row[0]) and url(row[1]) and istext(row[2]), "lead")
        else:
            require(isinstance(row, dict), "lead")
            for k in ("name", "url", "status"):
                require(istext(row.get(k)), "lead " + k)
            require(url(row.get("url")), "lead url")
            check_module_targets(row, "documentation.leads", row["name"])
    return b

def load(path):
    return validate(json.loads(path.read_text(encoding="utf-8-sig")))

def load_legacy_routing(path=ROUTING_PATH):
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(data, dict) and data.get("schema") == 1, "legacy routing schema")
    entries = data.get("routes")
    require(isinstance(entries, list), "legacy routing routes")
    routes = {}
    for item in entries:
        require(isinstance(item, dict), "legacy routing entry")
        batch, section = item.get("batch"), item.get("section")
        targets, rationale = item.get("targets"), item.get("rationale")
        require(istext(batch) and Path(batch).name == batch, "legacy routing batch")
        require(section in ROUTING_SECTIONS, "legacy routing section")
        require(isinstance(targets, list) and all(t in TARGETS for t in targets), "legacy routing targets")
        require(len(set(targets)) == len(targets) and istext(rationale), "legacy routing rationale")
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

def precedence(record):
    return ({"seed": 0, "research": 1, "original": 2}.get(record.get("quality"), 0),
            record.get("date", ""), record.get("batch", ""))

def semantic(record):
    return {k: v for k, v in record.items() if k not in PROVENANCE_FIELDS and k not in {"targets", "integration_status"}}

def add_record(bucket, key, record, conflicts, kind):
    previous = bucket.get(key)
    if previous is None:
        bucket[key] = record
        return
    all_targets = sorted(set(previous.get("targets", [])) | set(record.get("targets", [])))
    before, after = semantic(previous), semantic(record)
    fields = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    if fields:
        selected, rejected = (record, previous) if precedence(record) >= precedence(previous) else (previous, record)
        conflicts.append({
            "kind": kind, "identity": list(key), "fields": fields,
            "selected_batch": selected.get("batch", ""),
            "selected_quality": selected.get("quality", ""),
            "rejected_batch": rejected.get("batch", ""),
            "rejected_quality": rejected.get("quality", ""),
            "resolution": "automatic_precedence; review recommended"
        })
        bucket[key] = selected
    else:
        # Identical content may safely serve both apps while retaining one canonical record.
        bucket[key] = record if precedence(record) >= precedence(previous) else previous
    bucket[key]["targets"] = all_targets
    states = {}
    for app in destinations(all_targets):
        values = [x.get("integration_status", {}).get(app, "pending") for x in (previous, record)]
        if "blocked" in values:
            states[app] = "blocked"
        else:
            states[app] = min(values, key=lambda value: {"pending": 0, "prepared": 1, "integrated": 2}[value])
    bucket[key]["integration_status"] = states

def compile_batches(paths, routing_path=ROUTING_PATH):
    tutorials, catalogue, leads = {}, {}, {}
    conflicts, manifest = [], []
    batches = [(p, load(p)) for p in paths]
    routes = load_legacy_routing(routing_path)
    require(bool(batches), "no batches")
    originals = {
        (b.get("source_archive", {}).get("json_sha256"), norm(name))
        for _, b in batches if b["quality"] == "original" for name in b["tutorials"]
    }
    for path, batch in sorted(batches, key=lambda x: (x[1]["quality"] == "seed", x[1]["date"], x[0].name)):
        manifest.append({"batch": path.name, "date": batch["date"], "version": batch["version"],
                         "quality": batch["quality"], "limitations": batch["limitations"]})
        for name, raw in batch["tutorials"].items():
            if batch["quality"] == "seed" and (batch.get("source_archive", {}).get("json_sha256"), norm(name)) in originals:
                continue
            row = normalize_record(assign_targets({**raw, "firmware": name}, batch, path.name, "tutorials", routes), "firmware.tutorials")
            row.update(batch=path.name, quality=batch["quality"], date=batch["date"])
            key = (row["module"], norm(name), norm(row["goal"]))
            add_record(tutorials, key, row, conflicts, "tutorial")
        for raw in batch["catalogue"]:
            row = normalize_record(assign_targets(raw, batch, path.name, "catalogue", routes), "firmware.catalogue")
            row.update(batch=path.name, quality=batch["quality"], date=batch["date"])
            key = (row["module"], norm(row["name"]))
            add_record(catalogue, key, row, conflicts, "catalogue")
        for raw in batch["extra_leads"]:
            row = normalize_record(assign_targets(lead_record(raw), batch, path.name, "extra_leads", routes), "documentation.leads")
            row.update(batch=path.name, quality=batch["quality"], date=batch["date"])
            key = (row["module"], norm(row["name"]), row["url"])
            add_record(leads, key, row, conflicts, "lead")
    result = {
        "schema": 1, "contract_version": 2,
        "tutorials": sorted(tutorials.values(), key=lambda x: (x["module"], norm(x["firmware"]), norm(x["goal"]))),
        "catalogue": sorted(catalogue.values(), key=lambda x: (x["module"], norm(x["name"]))),
        "extra_leads": sorted(leads.values(), key=lambda x: (x["module"], norm(x["name"]))),
        "conflicts": conflicts, "batches": manifest,
        "routing_manifest": {"file": routing_path.name, "entries": len(routes)}
    }
    module_counts = defaultdict(lambda: {"records": 0, "targets": set()})
    for kind in ("tutorials", "catalogue", "extra_leads"):
        for row in result[kind]:
            info = module_counts[row["module"]]
            info["records"] += 1
            info["targets"].update(row["targets"])
    result["modules"] = {
        name: {"records": info["records"], "targets": sorted(info["targets"])}
        for name, info in sorted(module_counts.items())
    }
    return result

def app_index(data, app):
    result = {**data, "app": app}
    for kind in ("tutorials", "catalogue", "extra_leads"):
        result[kind] = [row for row in data[kind]
                        if app in row["targets"] or "shared" in row["targets"]]
    modules = defaultdict(lambda: {"records": 0, "targets": set()})
    for kind in ("tutorials", "catalogue", "extra_leads"):
        for row in result[kind]:
            modules[row["module"]]["records"] += 1
            modules[row["module"]]["targets"].update(row["targets"])
    result["modules"] = {name: {"records": info["records"], "targets": sorted(info["targets"])}
                         for name, info in sorted(modules.items())}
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

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    require(bool(re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z._-]{0,63}", args.version)), "unsafe version")
    all_data = compile_batches((ROOT / "batches").glob("*.json"))
    practice = app_index(all_data, "practice")
    analyzer = app_index(all_data, "analyzer")
    args.out.mkdir(parents=True, exist_ok=True)
    names = {
        "knowledge-index.json": practice,
        "practice-index.json": practice,
        "analyzer-index.json": analyzer,
        "all-index.json": all_data
    }
    paths = {}
    for filename, data in names.items():
        path = args.out / filename
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        paths[filename] = path
    report = {
        "schema": 1, "contract_version": 2, "conflict_count": len(all_data["conflicts"]),
        "conflicts": all_data["conflicts"],
        "note": "Automatic selection follows quality, date and batch name. Review conflicts before importing."
    }
    report_json = args.out / "conflict-report.json"
    report_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_md = args.out / "conflict-report.md"
    lines = ["# Informe de conflictos", "", "Conflictos detectados: " + str(len(all_data["conflicts"])), "",
             "La selección automática prioriza original, después research y seed; dentro del nivel usa fecha y nombre de lote. Revisar antes de importar.", ""]
    for item in all_data["conflicts"]:
        lines += ["## " + item["kind"] + ": " + " / ".join(item["identity"]),
                  "- Campos distintos: " + ", ".join(item["fields"]),
                  "- Seleccionado: " + item["selected_batch"] + " (" + item["selected_quality"] + ")",
                  "- Alternativa: " + item["rejected_batch"] + " (" + item["rejected_quality"] + ")", ""]
    report_md.write_text("\n".join(lines), encoding="utf-8")
    html_path = args.out / ("FM1-PRACTICE-KNOWLEDGE-v" + args.version + ".html")
    html_path.write_text(render(practice, args.version), encoding="utf-8")
    zip_path = args.out / ("FM1-PRACTICE-KNOWLEDGE-v" + args.version + ".zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in [*paths.values(), report_json, report_md, html_path]:
            archive.write(path, path.name)
    with zipfile.ZipFile(zip_path) as archive:
        require(archive.testzip() is None, "ZIP CRC")
    print(json.dumps({
        "tutorials": len(all_data["tutorials"]), "practice_tutorials": len(practice["tutorials"]),
        "analyzer_tutorials": len(analyzer["tutorials"]), "catalogue": len(all_data["catalogue"]),
        "leads": len(all_data["extra_leads"]), "conflicts": len(all_data["conflicts"]),
        "zip": str(zip_path)
    }))

if __name__ == "__main__":
    main()

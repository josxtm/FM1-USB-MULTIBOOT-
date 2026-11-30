"""Offline discovery of already documented sources. No network or operational claims."""
import hashlib
import json
from urllib.parse import urlsplit

from .reporter import write_json
from .router import SECTIONS, destinations


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def fingerprint(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def public_url(value):
    if not isinstance(value, str):
        return False
    try:
        url = urlsplit(value)
        return bool(url.scheme in ("https", "http") and url.hostname
                    and not url.username and not url.password)
    except ValueError:
        return False


def inventory(inputs, source_commit):
    sources = {}
    for section in SECTIONS:
        for record in inputs[section]:
            refs = {}
            primary = record.get("src") if section == "tutorials" else record.get("url")
            if public_url(primary):
                refs.setdefault(primary, set()).add("primary")
            for evidence in record.get("evidence", []):
                ref = evidence.get("reference")
                if public_url(ref):
                    refs.setdefault(ref, set()).add(evidence["kind"])
            for ref, kinds in refs.items():
                entry = {"section": section, "name": record.get("firmware", record.get("name")),
                         "version": record.get("ver", record.get("version")),
                         "goal": record.get("goal"), "module": record["module"],
                         "batch": record["batch"], "date": record["date"],
                         "targets": destinations(record["targets"]),
                         "verification_status": record.get("verification_status", "unverified"),
                         "reference_kinds": sorted(kinds), "record_sha256": fingerprint(record)}
                sources.setdefault(ref, {})[fingerprint(entry)] = entry
    rows = []
    for ref, entries in sorted(sources.items()):
        records = [entries[key] for key in sorted(entries)]
        rows.append({"url": ref, "records": records,
                     "last_documented_batch_date": max(row["date"] for row in records),
                     "record_count": len(records), "records_sha256": fingerprint(records)})
    return {"schema": 1, "source_commit": source_commit, "source_count": len(rows),
            "sources": rows,
            "scope": "Historical record fingerprints, not remote page hashes. Reuse candidates only; no freshness or source verification implied."}


def lookup(report, url=None, name=None):
    if url is None and name is None:
        raise ValueError("Specify URL or firmware name")
    if report.get("schema") != 1:
        raise ValueError("Unsupported source inventory")
    key = " ".join(name.casefold().split()) if name is not None else None
    results = []
    for source in report["sources"]:
        if url is not None and source["url"] != url:
            continue
        records = [row for row in source["records"]
                   if key is None or " ".join((row["name"] or "").casefold().split()) == key]
        if records:
            results.append({"url": source["url"], "records": records})
    return {"source_commit": report["source_commit"], "matches": results,
            "scope": "Existing references only. Compare exact version, claim and evidence before deciding to reuse."}


def publish_inventory(out, inputs, source_commit):
    report = inventory(inputs, source_commit)
    write_json(out / "radar-source-inventory.json", report)
    return report

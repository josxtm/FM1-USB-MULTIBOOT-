#!/usr/bin/env python3
"""Import a routed Analyzer index as documentary evidence only."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
from urllib.parse import urlparse

def project(raw):
    data = json.loads(raw)
    if data.get("schema") != 1 or data.get("contract_version") != 2 or data.get("app") != "analyzer":
        raise ValueError("Expected analyzer-index.json, contract v2")
    if data.get("conflicts"):
        raise ValueError("Review unresolved conflicts before importing")
    rows = []
    for kind, items in (("tutorial", data["tutorials"]), ("catalogue", data["catalogue"]), ("lead", data["extra_leads"])):
        for item in items:
            targets = item["targets"]
            if not isinstance(targets, list) or not set(targets) <= {"practice", "analyzer", "shared"} or not set(targets) & {"analyzer", "shared"}:
                raise ValueError("Record not routed to analyzer")
            name = item["firmware"] if kind == "tutorial" else item["name"]
            source = item["src"] if kind == "tutorial" else item["url"]
            u = urlparse(source)
            if u.scheme not in ("http", "https") or not u.netloc:
                raise ValueError("Invalid documentary source")
            rows.append({"name": name, "kind": kind, "version": item["ver"] if kind == "tutorial" else item.get("version"),
                         "source": source, "evidenceLabel": item["typ"] if kind == "tutorial" else item["status"],
                         "module": item["module"], "targets": targets,
                         "verificationStatus": item["verification_status"], "evidence": item["evidence"],
                         "dependencies": item.get("dependencies", []), "integrationStatus": item.get("integration_status", {}),
                         "goal": item.get("goal"), "batch": item["batch"], "date": item["date"],
                         "quality": item.get("quality"), "physicalVerified": False, "allowsTx": False})
    return {"schema": 1, "origin": "FM1 analyzer-index.json",
            "sourceSha256": hashlib.sha256(raw).hexdigest(), "entries": rows,
            "batches": data["batches"], "conflicts": data["conflicts"],
            "allowsTx": False}

def sync_index(index, output, manifest=None):
    """Validate every input; avoid redundant writes and preserve the previous valid output."""
    raw = index.read_bytes()
    if manifest is not None:
        report = json.loads(manifest.read_bytes())
        if report.get("schema") != 1 or not report.get("source_commit"):
            raise ValueError("Invalid index fingerprint manifest")
        entry = report["indexes"]["analyzer-index.json"]
        canonical = json.dumps(json.loads(raw), ensure_ascii=False, sort_keys=True,
                               separators=(",", ":"), allow_nan=False).encode("utf-8")
        if (entry.get("app") != "analyzer"
                or entry.get("bytes_sha256") != hashlib.sha256(raw).hexdigest()
                or entry.get("canonical_sha256") != hashlib.sha256(canonical).hexdigest()
                or entry.get("size_bytes") != len(raw)):
            raise ValueError("Analyzer index does not match manifest")
    result = project(raw)
    expected = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if output.exists() and output.read_bytes() == expected:
        return result, False
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".documentary-", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(expected)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return result, True


def main():
    p = argparse.ArgumentParser()
    p.add_argument("index", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--manifest", type=Path, help="Verified index-fingerprints.json from the knowledge audit")
    args = p.parse_args()
    result, changed = sync_index(args.index, args.output, args.manifest)
    print(f"{len(result['entries'])} documentary entries; TX disabled; {'updated' if changed else 'unchanged'}")

if __name__ == "__main__":
    main()

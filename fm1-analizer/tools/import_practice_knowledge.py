#!/usr/bin/env python3
"""Import a consolidated Practice index as documentary evidence only."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

def project(raw):
    data = json.loads(raw)
    if data.get("schema") != 1:
        raise ValueError("Unsupported knowledge schema")
    rows = []
    for kind, items in (("tutorial", data["tutorials"]), ("catalogue", data["catalogue"])):
        for item in items:
            name = item["firmware"] if kind == "tutorial" else item["name"]
            source = item["src"] if kind == "tutorial" else item["url"]
            u = urlparse(source)
            if u.scheme not in ("http", "https") or not u.netloc:
                raise ValueError("Invalid documentary source")
            rows.append({"name": name, "kind": kind, "version": item["ver"] if kind == "tutorial" else item["version"],
                         "source": source, "evidence": item["typ"] if kind == "tutorial" else item["status"],
                         "goal": item.get("goal"), "batch": item["batch"], "date": item["date"],
                         "quality": item.get("quality"), "physicalVerified": False, "allowsTx": False})
    return {"schema": 1, "origin": "FM1 PRACTICE knowledge-index.json",
            "sourceSha256": hashlib.sha256(raw).hexdigest(), "entries": rows,
            "batches": data["batches"], "conflicts": data["conflicts"],
            "extraLeads": data["extra_leads"], "allowsTx": False}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("index", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    result = project(args.index.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(result['entries'])} documentary entries; TX disabled")

if __name__ == "__main__":
    main()

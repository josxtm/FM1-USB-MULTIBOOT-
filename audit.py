"""Inventory of locked dependency declarations from Cargo's local cache."""
import json, subprocess
packages = json.loads(subprocess.check_output(["cargo","metadata","--format-version","1","--frozen"]))["packages"]
for p in sorted(packages,key=lambda x:x["name"]):
    if p["source"]:
        print(p["name"], p["version"], p["license"] or "REVIEW")

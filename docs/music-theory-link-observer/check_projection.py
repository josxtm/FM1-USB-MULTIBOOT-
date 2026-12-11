"""Reproduce the exact browser projection check against the pinned CORE catalogue.
Usage: python check_projection.py --core PATH_TO_BUILT_CORE [--app PATH_TO_APP_JS]
Requires Python 3 and Node.js; no hardware/network.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SHA = "d9e08c1ff738dbce5a01c3ca750c952b1ad718483b292dd8dd468b33b669f424"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--app", type=Path, default=Path(__file__).resolve().parents[2]/"fm1-link/web/app.js")
    args = parser.parse_args()
    data = (args.core/"catalog.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise SystemExit("Unexpected catalogue SHA-256")
    catalogue = json.loads(data)
    sys.path.insert(0, str(args.core.resolve()))
    from engine import recognize
    app = args.app.read_text(encoding="utf-8")
    projection = app[app.index("// Generated projection of CORE v1.0.0;"):app.index("function currentHarmony(){")]
    line = next(s for s in projection.splitlines() if s.startswith("const HARMONIC_CHORDS="))
    expected = [[e["name"], sum(1 << p for p in e["pitch_classes"])] for e in catalogue["chords"]]
    if json.loads(line[len("const HARMONIC_CHORDS="):-1]) != expected:
        raise SystemExit("Projection differs from canonical catalogue")
    cases = [list(range(12))] + [sorted({(p+r)%12 for p in e["pitch_classes"]}) for e in catalogue["chords"] for r in range(12)]
    js = projection + '\nconst fs=require("fs");console.log(JSON.stringify(JSON.parse(fs.readFileSync(0,"utf8")).map(x=>harmonicResult(x).candidates.map(y=>({id:y.id,root:y.root,missing:0})))));'
    results = json.loads(subprocess.check_output(["node","-e",js], input=json.dumps(cases).encode()))
    key = lambda row: (row["id"], row["root"])
    if len(results) != len(cases):
        raise SystemExit("Missing recognition results")
    for notes, result in zip(cases, results):
        expected = recognize(catalogue, notes, "chords", "exact") if len(notes) >= 3 else []
        if sorted(result, key=key) != sorted(expected, key=key):
            raise SystemExit(f"Candidate mismatch: {notes}")
    print(f"PASS: {len(cases)} comparisons against CORE; minimum three pitch classes")

if __name__ == "__main__":
    main()

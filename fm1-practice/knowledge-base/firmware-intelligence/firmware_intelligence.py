"""Offline FWI planner: no network or firmware execution."""
import argparse
import hashlib
import json
import math
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlparse

PLAN = "FWI-001/1.0"
WEIGHTS = {"bass":20,"sequencing":20,"modulation":15,"automation":15,
           "midi_sync":10,"effects":10,"stability":10}
HEX = re.compile(r"[a-f0-9]{64}")
SAFE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()

def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def https(value):
    p = urlparse(value)
    return p.scheme == "https" and bool(p.hostname) and p.username is None and p.password is None

def rank(data):
    if (data.get("metric") != "hub_installs" or data.get("coverage") != "complete"
            or data.get("source_authorized") is not True
            or not https(data.get("source_url", "")) or not data.get("observed_at")):
        raise ValueError("BLOCKED_RANKING: missing authorized complete installation data")
    rows = data["firmwares"]
    seen = set()
    for r in rows:
        k = r["firmware"]
        if not isinstance(k,str) or not SAFE.fullmatch(k) or k.casefold() in seen:
            raise ValueError("duplicate or invalid firmware ID")
        seen.add(k.casefold())
        if type(r["installs"]) is not int or r["installs"] < 0:
            raise ValueError("invalid installation count")
    return sorted(rows, key=lambda r: (-r["installs"],r["firmware"]))[:10]

def safe_dir(root, name):
    p = root / name
    if p.is_symlink() or not p.is_dir() or p.resolve().parent != root:
        raise ValueError("invalid private directory: " + name)
    return p

def immutable_json(path, obj):
    payload = canonical(obj) + b"\n"
    if path.is_symlink():
        raise ValueError("refusing symlink")
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".fwi-")
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        try:
            os.link(temp, path)  # exclusive publish, never overwrite
        except FileExistsError:
            if path.is_symlink() or path.read_bytes() != payload:
                raise ValueError("immutable job conflict")
    finally:
        os.unlink(temp)

def plan(data, root):
    root = Path(root).resolve(strict=True)
    originals = safe_dir(root, "01-ORIGINALS")
    queue = safe_dir(root, "03-TEST-QUEUE")
    out = []
    for r in rank(data):
        ident = {k:r[k] for k in ("firmware","version","hardware","sha256")}
        ident["plan_version"] = PLAN
        job_id = hashlib.sha256(canonical(ident)).hexdigest()
        result = {"job_id":job_id, **ident}
        if (r.get("rights_verified") is not True or not r.get("license")
                or not https(r.get("upstream_url","")) or not HEX.fullmatch(r["sha256"])
                or type(r.get("size")) is not int or r["size"] <= 0):
            result["status"] = "BLOCKED_METADATA"
        else:
            p = originals / (r["sha256"] + ".fwsc")
            if p.is_symlink():
                result["status"] = "BLOCKED_PATH"
            elif not p.is_file():
                result["status"] = "WAITING_DOWNLOAD"
            elif p.stat().st_size != r["size"] or sha_file(p) != r["sha256"]:
                result["status"] = "BLOCKED_HASH"
            else:
                job = {"schema":1,"job_id":job_id,**ident,"size":r["size"],
                       "original":p.name,"requires_isolation":True,
                       "physical_validation":False}
                immutable_json(queue / (job_id + ".json"), job)
                result["status"] = "QUEUED"
        out.append(result)
    return out

def score(report):
    metrics = report.get("metrics",{})
    values = {}
    for key, weight in WEIGHTS.items():
        m = metrics.get(key,{})
        v = m.get("value")
        if (m.get("status") != "PASS" or type(v) not in (int,float)
                or not math.isfinite(v) or not 0 <= v <= 100
                or type(m.get("repetitions")) is not int or m["repetitions"] < 3
                or not HEX.fullmatch(str(m.get("evidence_sha256","")))):
            continue
        values[key] = v
    comparable = all(HEX.fullmatch(str(report.get(k,""))) for k in
                     ("firmware_sha256","engine_sha256","fixture_sha256"))
    complete = comparable and len(values)==len(WEIGHTS)
    return {"profile":"BB-001","coverage":len(values)/len(WEIGHTS),
            "score":sum(values[k]*w for k,w in WEIGHTS.items())/100 if complete else None,
            "status":"PROVISIONAL_SOFTWARE" if complete else "INCOMPLETE",
            "physical_validation":False}

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("plan"); p.add_argument("--manifest",required=True); p.add_argument("--root",required=True)
    p=sub.add_parser("score"); p.add_argument("--report",required=True)
    args=parser.parse_args()
    with open(args.manifest if args.cmd=="plan" else args.report,encoding="utf-8") as f:
        data=json.load(f)
    print(json.dumps(plan(data,args.root) if args.cmd=="plan" else score(data),indent=2))

if __name__=="__main__":
    main()

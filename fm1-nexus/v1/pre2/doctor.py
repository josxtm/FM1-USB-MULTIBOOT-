#!/usr/bin/env python3
"""Verify a pinned local NEXUS package manifest, without executing its contents."""
import json
from pathlib import Path
import platform
import shutil
import sys
import unicodedata
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import nexus as n
MANIFEST="DISTRIBUTION.json"
SCHEMA="fm1.nexus.distribution/v1"
VERSION="1.0.0-pre2"
MAX_FILES=256
MAX_FILE=2*1024**2
MAX_TOTAL=32*1024**2
REQUIRED={
 "LEEME.txt","fm1-nexus/nexus.py","fm1-nexus/nexusctl.py","fm1-nexus/n2/nexus_history.py",
 "fm1-nexus/n3/guide_qa.py","fm1-nexus/n4/timing_qa.py","fm1-nexus/n4/clock_driver.mjs",
 "fm1-nexus/n5/catalog.py","fm1-nexus/v1/envelope.py","fm1-nexus/v1/envelope.schema.json",
 "fm1-nexus/v1/pre2/doctor.py","fm1-nexus/v1/pre2/nexus_v1.py",
 "fixtures/catalog/FM1-UNIVERSE.json","fixtures/catalog/PROJECTS.json",
 "fixtures/history/public-request-results.json","fixtures/history/hosted-profile-matrix.json",
 "fixtures/guide/template.html","fixtures/timing/exact_time.py","fixtures/timing/clock.mjs",
 "fixtures/timing/json.mjs","inputs/core.json","inputs/history.json","inputs/guide.json",
 "inputs/timing.json","inputs/catalog.json",
 "fm1-practice/knowledge-base/emulator/headless/lab_contract.py",
 "fm1-practice/knowledge-base/emulator/headless/lab_wasm_verify.py"
}
def member_name(path):
    parts=n.segments(path)
    n.need(all(not s.startswith(".") and not any(ord(ch)<32 for ch in s) for s in parts),
           "invalid package member name")
    n.need(unicodedata.normalize("NFC",path)==path,"package name normalization")
    n.need(path=="LEEME.txt" or parts[0] in {"fm1-nexus","fm1-practice","fixtures","inputs"},
           "package member outside distribution scope")
    n.need(path.endswith((".py",".mjs",".json",".html",".md",".log",".txt","SHA256SUMS")),
           "unsupported package member")
    return path.casefold()
def inspect(root,pin):
    n.need(type(pin) is str and n.SHA.fullmatch(pin),"external manifest pin required")
    try:raw=n.bounded_read(root,MANIFEST,n.MAX_JSON)
    except (OSError,n.Rejected) as e:raise n.Blocked("manifest missing or inaccessible") from e
    if n.digest(raw)!=pin:raise n.Blocked("manifest SHA-256 mismatch")
    d=n.decode(raw)
    n.need(type(d) is dict and set(d)=={"schema","version","entries"} and
           d["schema"]==SCHEMA and d["version"]==VERSION and
           type(d["entries"]) is list and 1<=len(d["entries"])<=MAX_FILES,"manifest schema")
    seen=set();paths=set();total=0
    for item in d["entries"]:
        n.need(type(item) is dict and set(item)=={"path","bytes","sha256"} and
               type(item["path"]) is str and type(item["bytes"]) is int and
               0<item["bytes"]<=MAX_FILE and type(item["sha256"]) is str and n.SHA.fullmatch(item["sha256"]),"member fields")
        key=member_name(item["path"])
        n.need(key not in seen,"duplicate package member")
        seen.add(key);paths.add(item["path"]);total+=item["bytes"]
        n.need(total<=MAX_TOTAL,"package total budget")
    n.need(REQUIRED<=paths,"required package member missing from manifest")
    checked=0
    for item in d["entries"]:
        try:b=n.bounded_read(root,item["path"],MAX_FILE)
        except (OSError,n.Rejected):return {"status":"PACKAGE_MISMATCH","verified_members":checked,"declared_members":len(paths),"reason":"member missing or inaccessible"}
        if len(b)!=item["bytes"] or n.digest(b)!=item["sha256"]:
            return {"status":"PACKAGE_MISMATCH","verified_members":checked,"declared_members":len(paths),"reason":"member size or hash mismatch"}
        checked+=1
    return {"status":"PACKAGE_CONTENT_MATCHED","verified_members":checked,
            "declared_members":len(paths),"declared_bytes":total,"manifest_sha256":pin,
            "extra_members":"NOT_CHECKED","host_runtime":{"python":platform.python_version(),
            "linux":sys.platform.startswith("linux"),"node_discovery":"DISCOVERED_NOT_EXECUTED" if shutil.which("node") else "NOT_FOUND"}}
def main(argv=None):
    try:
        p=n.Parser(description=__doc__);p.add_argument("--package-root",required=True)
        p.add_argument("--manifest-sha256",required=True);a=p.parse_args(argv)
        out=inspect(a.package_root,a.manifest_sha256);code=0 if out["status"]=="PACKAGE_CONTENT_MATCHED" else 2
    except n.Blocked as e:out={"status":"BLOCKED","reason":str(e)};code=3
    except (n.Rejected,OSError,ValueError,TypeError,KeyError,RecursionError,OverflowError):
        out={"status":"REJECTED","reason":"invalid package manifest or parameters"};code=2
    out.update(schema="fm1.nexus.doctor/v1",version=VERSION,signature="NOT_VERIFIED",
               backend_execution="NOT_EXECUTED",production_admission="NOT_GRANTED",live_status="UNKNOWN")
    print(json.dumps(out,sort_keys=True,ensure_ascii=True,allow_nan=False));return code
if __name__=="__main__":raise SystemExit(main())

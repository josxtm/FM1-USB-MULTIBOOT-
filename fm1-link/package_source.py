#!/usr/bin/env python3
"""Build a deterministic source bundle from a committed tree, never live files."""
import argparse
import hashlib
import io
import json
import re
import subprocess
import zipfile
from pathlib import Path

FILES=(
    "README.md","router.py","usb_router.py","midi_engine.py","steppa_profile.py","alsa_bridge.py",
    "control.py","recovery.py","web_gateway.py","profile_store.py","ap_config.py","install_appliance.py","enroll_usb.py",
    "enrollment/index.html","enrollment/app.js","enrollment/style.css",
    "commission_seed.py","enrollment/prepare_sd.html","setup_boot.py","headless_session.py",
    "systemd/setup/fm1-link-setup-ap.service","systemd/setup/fm1-link-setup-http.service",
    "routes.example.json","bindings.example.json","profile.example.json",
    "profiles/shrub-163-dual.example.json","profiles/steppa-normal.example.json",
    "profiles/steppa-jam-diagnostic.example.json",
    "web/index.html","web/style.css","web/app.js",
    "network/fm1-link.nft","network/ap_lifecycle.py",
    "systemd/system/fm1-link-appliance.target","systemd/system/fm1-link-ap.service",
    "systemd/system/fm1-link-midi.service","systemd/system/fm1-link-http.service",
)

def git(*args):
    return subprocess.check_output(["git",*args])

def read_sources(commit, command=git):
    if not re.fullmatch(r"[a-f0-9]{40}",commit):
        raise ValueError("use exact commit SHA")
    result={}
    for path in sorted(FILES):
        full="fm1-link/"+path
        entry=command("ls-tree",commit,"--",full).decode().strip()
        meta,sep,name=entry.partition("\t")
        if not sep or name!=full or meta.split()[:2] not in (["100644","blob"],["100755","blob"]):
            raise ValueError("missing or nonregular committed source: "+full)
        result[path]=command("show",commit+":"+full)
    return result

def archive(commit, sources):
    if not re.fullmatch(r"[a-f0-9]{40}",commit) or set(sources)!=set(FILES):
        raise ValueError("invalid source set")
    manifest={"schema":1,"commit":commit,"type":"experimental-source-bundle",
              "physical_validation":"not_certified","sd_image":False,
              "files":{k:hashlib.sha256(v).hexdigest() for k,v in sorted(sources.items())}}
    payload={**sources,"MANIFEST.json":(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()}
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
        for path,data in sorted(payload.items()):
            info=zipfile.ZipInfo("fm1-link/"+path,date_time=(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,data)
    return out.getvalue()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit",required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    data=archive(args.commit,read_sources(args.commit))
    args.out.mkdir(parents=True,exist_ok=True)
    path=args.out/("FM1-LINK-source-"+args.commit[:12]+".zip")
    with path.open("xb") as f:f.write(data)
    with path.with_suffix(".zip.sha256").open("x") as f:
        f.write(hashlib.sha256(data).hexdigest()+"  "+path.name+"\n")
    print(path)

if __name__=="__main__":
    main()

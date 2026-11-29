#!/usr/bin/env python3
"""Import the textual JSON from an authorised local archive, not external assets."""
import argparse, json, zipfile, hashlib, re
from pathlib import Path
from build import ROOT, validate
def main():
    p=argparse.ArgumentParser();p.add_argument("archive",type=Path);p.add_argument("--date",required=True);p.add_argument("--id",required=True);a=p.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,80}",a.id): raise ValueError("unsafe id")
    with zipfile.ZipFile(a.archive) as z:
        names=[n for n in z.namelist() if Path(n).name.startswith("TUTORIALES-FM1-") and n.endswith(".json")]
        if len(names)!=1: raise ValueError("expected exactly one tutorials JSON")
        if z.getinfo(names[0]).file_size>10_000_000: raise ValueError("oversized JSON")
        data=z.read(names[0])
    b=json.loads(data.decode("utf-8-sig"))
    b.update(date=a.date,quality="original",limitations=b.get("research_update",{}).get("limitations","Importación de texto propio; ver evidencia individual. No certifica pruebas físicas."),source_archive={"name":a.archive.name,"sha256":hashlib.sha256(a.archive.read_bytes()).hexdigest(),"json_sha256":hashlib.sha256(data).hexdigest()})
    validate(b)
    dest=ROOT/"batches"/(a.date+"-"+a.id+".json")
    with dest.open("x",encoding="utf-8") as f: json.dump(b,f,ensure_ascii=False,indent=2);f.write("\n")
    print(dest)
if __name__=="__main__": main()

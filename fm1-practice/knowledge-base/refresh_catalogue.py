#!/usr/bin/env python3
"""Read public catalog metadata once per UTC day. No firmware download."""
import argparse, datetime as dt, json, re, sys, urllib.request
from pathlib import Path
from urllib.parse import urljoin,urlparse
from cho.reporter import write_text
ROOT=Path(__file__).resolve().parent
HUB="https://thefirmwarehub.com/"
COL="https://raw.githubusercontent.com/2bbb/fm1-firmware-collection/main/catalog/firmwares.json"
UA="FM1-PRACTICE-Catalog/1.3 (+https://github.com/josxtm/FM1-USB-MULTIBOOT-)"
KINDS={"groove":"Groovebox","synth":"Sintetizador","drums":"Percusión","sampler":"Sampler","sample":"Sampler","chords":"Acordes","controller":"Control MIDI","midi":"Control MIDI","dev":"Desarrollo","other":"Otros","ambient":"Ambient / generativo","generative":"Ambient / generativo"}
def txt(x): return x.strip() if isinstance(x,str) else ""
def num(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)): return None
    return x if 0<=x<1e12 else None
def safe(x,base=""):
    if not isinstance(x,str) or not x.strip(): return ""
    x=urljoin(base,x) if base else x
    p=urlparse(x)
    return x if p.scheme=="https" and p.netloc and not p.username and not p.password else ""
def repo_url(r): return "https://github.com/"+r if re.fullmatch(r"[\w.-]+/[\w.-]+",r or "") else ""
def norm(x): return " ".join(txt(x).casefold().split())
def slug(x): return re.sub(r"[^a-z0-9_-]","",norm(x))
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as response:
        raw=response.read(15_000_001)
    if len(raw)>15_000_000: raise ValueError("catalog exceeds size limit")
    data=json.loads(raw)
    if not isinstance(data,dict) or not isinstance(data.get("firmwares"),list): raise ValueError("unknown catalog schema")
    return data
def picture(x):
    for k in ("picture","image","img","thumbnail","cover"):
        p=x.get(k)
        if isinstance(p,dict): p=p.get("url") or p.get("src")
        if safe(p,HUB): return safe(p,HUB)
    return ""
def date(x):
    s=txt(x)[:10]
    try: return dt.date.fromisoformat(s).isoformat()
    except ValueError: return ""
def hub_rows(data,seed):
    result=[]; seen=set()
    for x in data["firmwares"]:
        if not isinstance(x,dict) or not txt(x.get("name")): continue
        p=txt(x.get("product"))
        if p and not re.match(r"^fm[-_ ]?1(?:$|[-_ ])",p,re.I): continue
        n=txt(x["name"]); i=txt(x.get("id")) or slug(n); r=txt(x.get("repo")); k="hub:"+i
        if not i or k in seen: raise ValueError("missing or duplicate Hub ID")
        seen.add(k)
        v=txt(x.get("version")); kinds=x.get("kinds") or x.get("kind"); kind=kinds[0] if isinstance(kinds,list) and kinds else kinds
        kind=KINDS.get(txt(kind),txt(kind) or "Otros")
        if x.get("ambient") is True: kind=KINDS["ambient"]
        prev=next((z for z in seed["hub_rows"] if z["id"]==i and z["version"]==v),None)
        rating=x.get("rating")
        rat=num(rating.get("average",rating.get("avg"))) if isinstance(rating,dict) else num(rating)
        votes=num(rating.get("count")) if isinstance(rating,dict) else num(x.get("votes"))
        if rat is not None and rat>5: rat=None
        author=txt(x.get("author")) or txt(x.get("maker")) or (r.split("/")[0] if repo_url(r) else "")
        result.append({"key":k,"id":i,"name":n,"author":author,"version":v,"date":date(x.get("published") or x.get("date")),"dateType":"Release","kind":kind,"desc":prev["desc"] if prev else kind+". Consulta el proyecto original para la descripción del autor.","installs":num(x.get("installs")),"stars":num(x.get("stars")),"rating":rat,"votes":votes,"repo":r if repo_url(r) else "","url":safe(x.get("site")) or repo_url(r) or HUB,"release":safe(x.get("release")),"play":safe(x.get("play")),"editor":safe(x.get("editor")),"chip":txt(x.get("chip")),"beta":x.get("beta") is True,"src":"Hub","pkg":txt(x.get("pkg")),"tag":txt(x.get("tag")),"image":picture(x) or (prev or {}).get("image","")})
    if not result: raise ValueError("no FM-1 rows")
    return sorted(result,key=lambda x:x["key"])
def collection_rows(data,hub,seed):
    rows=[]; repos={norm(x.get("repo")) for x in hub if x.get("repo")}
    names={norm(x["name"]) for x in hub}; seen=set()
    for x in data["firmwares"]:
        if not isinstance(x,dict) or x.get("archived") or x.get("hub"): continue
        r=txt(x.get("repo")); ru=repo_url(r)
        if not ru or norm(r) in repos or norm(r) in seen: continue
        evidence=r+" "+txt(x.get("description"))
        if re.search(r"pocket.amp|smk.?37(?!.*fm.?1)|unbricker|downloader|flasher|emulator|bootloader",evidence,re.I) or not re.search(r"fm.?1\b|fm.?1[-_]|m-vave fm",evidence,re.I): continue
        assets=[a for a in (x.get("upstream_releases") or []) if isinstance(a,dict) and re.search(r"\.fwsc$",txt(a.get("name")),re.I) and not re.search(r"smk.?37|elite|p37",txt(a.get("name")),re.I)]
        if not assets: continue
        a=max(assets,key=lambda a:txt(a.get("published"))); name=r.split("/")[-1]
        if norm(name) in names: continue
        seen.add(norm(r))
        rows.append({"key":"git:"+r,"id":"","name":name,"author":r.split("/")[0],"version":txt(a.get("tag")),"date":date(a.get("published")),"dateType":"Release","kind":"Otros","desc":"Paquete publicado por el desarrollador. Consultar el proyecto original.","installs":None,"stars":num(x.get("stars")),"rating":None,"votes":None,"repo":r,"url":ru,"release":safe(a.get("url")) or ru+"/releases","pkg":txt(a.get("name")),"tag":txt(a.get("tag")),"beta":a.get("prerelease") is True,"src":"GitHub","image":""})
    return sorted(rows,key=lambda x:x["key"])
def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=ROOT/"catalogue");a=p.parse_args()
    seed=json.loads((a.root/"seed.json").read_text()); dest=a.root/"latest.json"; prev=json.loads(dest.read_text())
    today=dt.datetime.now(dt.timezone.utc).date().isoformat()
    if prev.get("last_attempt_utc")==today:
        print("Already attempted today; preserve snapshot.");return
    snap=dict(prev);snap["last_attempt_utc"]=today;snap["status"]=dict(prev.get("status",{}));errors=[]
    try:
        raw=get_json(HUB+"catalog.json");h=hub_rows(raw,seed)
        if len(h)<max(1,len(prev["hub_rows"])//2): raise ValueError("suspected incomplete Hub catalog")
        snap["hub_rows"]=h;snap["status"]["hub"]="ok";snap["updated"]=date(raw.get("updated")) or today;snap["hub_checked_utc"]=today
    except Exception as e:
        snap["status"]["hub"]="error; last good snapshot preserved";errors.append("Hub: "+str(e))
    try:
        raw=get_json(COL);c=collection_rows(raw,snap["hub_rows"],seed)
        snap["external_rows"]=c;snap["status"]["collection"]="ok";snap["collection_checked_utc"]=today
    except Exception as e:
        snap["status"]["collection"]="error; last good snapshot preserved";errors.append("Collection: "+str(e))
    snap["errors"]=errors
    write_text(dest,json.dumps(snap,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"hub":len(snap["hub_rows"]),"external":len(snap["external_rows"]),"status":snap["status"],"errors":errors},ensure_ascii=False))
if __name__=="__main__":main()

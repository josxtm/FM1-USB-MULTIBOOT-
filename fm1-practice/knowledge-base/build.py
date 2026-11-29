#!/usr/bin/env python3
"""Build an offline, independently viewable knowledge module."""
import argparse, json, re, zipfile, html, datetime
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
def norm(s): return " ".join(s.casefold().split())
def require(ok,msg):
    if not ok: raise ValueError(msg)
def istext(v): return isinstance(v,str) and bool(v.strip())
def url(v):
    return istext(v) and urlparse(v).scheme in ("http","https") and bool(urlparse(v).netloc)
def validate(b):
    require(isinstance(b,dict) and b.get("schema")==1,"schema")
    for k in ("version","date","quality","limitations"): require(istext(b.get(k)),k)
    datetime.date.fromisoformat(b["date"])
    require(b["quality"] in ("seed","original","research"),"quality")
    require(isinstance(b.get("tutorials"),dict),"tutorials")
    for n,t in b["tutorials"].items():
        require(istext(n) and isinstance(t,dict),"firmware")
        for k in ("ver","typ","goal","warning"): require(istext(t.get(k)),n+" "+k)
        require(url(t.get("src")),n+" src")
        require(isinstance(t.get("steps"),list) and t["steps"] and all(map(istext,t["steps"])),n+" steps")
    require(isinstance(b.get("catalogue"),list),"catalogue")
    for r in b["catalogue"]:
        for k in ("name","version","kind","status"): require(istext(r.get(k)),"catalogue "+k)
        require(url(r.get("url")),"catalogue url")
    require(isinstance(b.get("extra_leads"),list),"extra_leads")
    for r in b["extra_leads"]:
        require(isinstance(r,list) and len(r)==3 and istext(r[0]) and url(r[1]) and istext(r[2]),"lead")
    return b
def load(p): return validate(json.loads(p.read_text(encoding="utf-8-sig")))
def compile_batches(paths):
    ts,cs,ls,conflicts,manifest={},{},{},[],[]
    batches=[(p,load(p)) for p in paths]
    require(bool(batches),"no batches")
    originals={(b.get("source_archive",{}).get("json_sha256"),norm(n)) for _,b in batches if b["quality"]=="original" for n in b["tutorials"]}
    for p,b in sorted(batches,key=lambda x:(x[1]["quality"]!="seed",x[1]["date"],x[0].name)):
        manifest.append({"batch":p.name,"date":b["date"],"version":b["version"],"quality":b["quality"],"limitations":b["limitations"]})
        for n,t in b["tutorials"].items():
            if b["quality"]=="seed" and (b.get("source_archive",{}).get("json_sha256"),norm(n)) in originals:
                continue
            key=(norm(n),norm(t["goal"]))
            if key in ts:
                conflicts.append({"firmware":n,"goal":t["goal"],"previous":ts[key]["batch"],"selected":p.name})
            ts[key]={**t,"firmware":n,"batch":p.name,"quality":b["quality"],"date":b["date"]}
        for r in b["catalogue"]: cs[norm(r["name"])]={**r,"batch":p.name,"date":b["date"]}
        for r in b["extra_leads"]: ls[(norm(r[0]),r[1])]=r
    return {"schema":1,"tutorials":sorted(ts.values(),key=lambda x:norm(x["firmware"])),"catalogue":sorted(cs.values(),key=lambda x:norm(x["name"])),"extra_leads":list(ls.values()),"conflicts":conflicts,"batches":manifest}
def render(d,version):
    e=lambda x:html.escape(str(x),quote=True)
    parts=['<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>FM1 PRACTICE - Conocimiento</title><style>body{font:16px system-ui;background:#101717;color:#e8eeee;margin:auto;max-width:1100px;padding:18px}a{color:#70ded0}details,section{border:1px solid #344646;padding:12px;margin:10px 0;border-radius:8px}summary{cursor:pointer;font-weight:bold;color:#83e2d3}small{color:#adc0bd}input{font:inherit;width:95%;padding:10px}li{margin:7px 0}p{line-height:1.5}</style><h1>FM1 PRACTICE !! · Base de conocimiento '+e(version)+'</h1><p>Módulo independiente. No certifica traducciones completas ni pruebas físicas.</p><p>'+str(len(d["tutorials"]))+' tutoriales · '+str(len(d["catalogue"]))+' fichas locales · '+str(len(d["extra_leads"]))+' pistas documentales</p><label>Buscar firmware <input id="q" type="search" placeholder="Nombre o palabra"></label><h2>Tutoriales por firmware</h2>']
    for t in d["tutorials"]:
        parts.append('<details data-search><summary>'+e(t["firmware"])+' — '+e(t["goal"])+'</summary><p><small>'+e(t["ver"])+' · '+e(t["typ"])+' · '+e(t["quality"])+' · '+e(t["date"])+'</small></p>')
        if t.get("summary"): parts.append('<p>'+e(t["summary"])+'</p>')
        parts.append('<ol>'+''.join('<li>'+e(s)+'</li>' for s in t["steps"])+'</ol>')
        if t.get("result"): parts.append('<p>Resultado: '+e(t["result"])+'</p>')
        parts.append('<p>Precaución: '+e(t["warning"])+'</p><p><a href="'+e(t["src"])+'">Fuente original</a></p></details>')
    parts.append('<h2>Inventario documental</h2>')
    for r in d["catalogue"]: parts.append('<section data-search><b>'+e(r["name"])+'</b> · '+e(r["version"])+' · '+e(r["kind"])+' · '+e(r["status"])+' · <a href="'+e(r["url"])+'">Fuente</a></section>')
    parts.append('<h2>Referencias pendientes</h2>')
    for n,u,s in d["extra_leads"]: parts.append('<section data-search><a href="'+e(u)+'">'+e(n)+'</a> · '+e(s)+'</section>')
    parts.append('<h2>Trazabilidad y limitaciones</h2>')
    for b in d["batches"]: parts.append('<p>'+e(b["batch"])+': '+e(b["limitations"])+'</p>')
    parts.append('<p>Conflictos de identidad registrados: '+str(len(d["conflicts"]))+'</p><script>document.getElementById("q").addEventListener("input",function(){let q=this.value.toLowerCase();document.querySelectorAll("[data-search]").forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(q))})</script></html>')
    return "".join(parts)
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--version",required=True);a=p.parse_args()
    require(re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z._-]{0,63}",a.version),"unsafe version")
    d=compile_batches((ROOT/"batches").glob("*.json"));a.out.mkdir(parents=True,exist_ok=True)
    name="FM1-PRACTICE-KNOWLEDGE-v"+a.version
    jp=a.out/"knowledge-index.json";hp=a.out/(name+".html");zp=a.out/(name+".zip")
    jp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");hp.write_text(render(d,a.version),encoding="utf-8")
    with zipfile.ZipFile(zp,"w",zipfile.ZIP_DEFLATED) as z:
        z.write(jp,jp.name);z.write(hp,hp.name)
    with zipfile.ZipFile(zp) as z: require(z.testzip() is None,"ZIP CRC")
    print(json.dumps({"tutorials":len(d["tutorials"]),"catalogue":len(d["catalogue"]),"leads":len(d["extra_leads"]),"zip":str(zp)}))
if __name__=="__main__": main()

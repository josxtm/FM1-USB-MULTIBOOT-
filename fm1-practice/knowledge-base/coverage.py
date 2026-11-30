#!/usr/bin/env python3
"""Build a conservative documentation inventory; matching uses exact normalized names only."""
import argparse, collections, csv, html, json, zipfile
from pathlib import Path
from urllib.parse import urlparse

def norm(s): return ' '.join(s.casefold().split())
def safe_url(s): return isinstance(s,str) and urlparse(s).scheme=='https' and bool(urlparse(s).netloc)
def lead_fields(row):
    if isinstance(row,dict): return str(row.get('name','')),str(row.get('url','')),str(row.get('status',''))
    if isinstance(row,(list,tuple)) and len(row)>=3: return str(row[0]),str(row[1]),str(row[2])
    return '','',''
def build(snapshot, index, investigations=None):
    investigations = investigations or {}
    allowed = {'DOCUMENTACION INSUFICIENTE', 'MANUAL NO LOCALIZADO', 'BLOQUEADO'}
    for key, record in investigations.items():
        if record.get('status') not in allowed or not record.get('date') or not record.get('searches') or not record.get('reason'):
            raise ValueError('Investigación sin evidencia suficiente: ' + key)
        if not all(isinstance(q, dict) and safe_url(q.get('url')) and q.get('result') for q in record['searches']):
            raise ValueError('Búsqueda sin fuente o resultado: ' + key)
    rows=snapshot['hub_rows']+snapshot['external_rows']; assert len({x['key'] for x in rows})==len(rows)
    tutorials=collections.defaultdict(list); leads=collections.defaultdict(list); old={norm(x['name']):x for x in index['catalogue']}
    for t in index['tutorials']: tutorials[norm(t['firmware'])].append(t)
    for lead in index['extra_leads']:
        n,u,s=lead_fields(lead)
        if n: leads[norm(n)].append({'url':u,'description':s})
    if set(investigations) - {x['key'] for x in rows}: raise ValueError('Identificador de investigación desconocido')
    result=[]
    for row in rows:
        n=norm(row['name']); ts=tutorials[n]; ls=leads[n]; prior=old.get(n,{})
        if ts: status='TUTORIAL DOCUMENTAL'; nextstep='Contrastar versión instalada y ensayar; no certificado físicamente.'
        elif row['key'] in investigations: status=investigations[row['key']]['status']; nextstep=investigations[row['key']]['reason']
        elif ls or prior.get('status')=='Referencia localizada': status='REFERENCIA LOCALIZADA'; nextstep='Abrir fuente primaria, confirmar manual y redactar ejercicio.'
        else: status='PENDIENTE DE INVESTIGAR'; nextstep='Revisar README, Wiki, docs, sitio y vídeos; registrar resultado.'
        refs=[{'url':t['src'],'description':t['typ'],'version':t['ver']} for t in ts]+ls
        if not ts and prior.get('status')=='Referencia localizada' and safe_url(prior.get('url')): refs.append({'url':prior['url'],'description':'Referencia del inventario local; contenido no certificado'})
        result.append({'id':row['key'],'firmware':row['name'],'version_catalogo':row.get('version',''),'origen':row['src'],'repositorio':row.get('repo',''),'web':row.get('url',''),'emulador':row.get('play',''),'instalaciones_hub':row.get('installs'),'estado_documental':status,'tutoriales':len(ts),'referencias':refs,'version_documental':[t['ver'] for t in ts],'coincidencia_version':('EXACTA TEXTUAL' if any(norm(t['ver']).lstrip('v')==norm(row.get('version','')).lstrip('v') for t in ts) else 'NO CONFIRMADA' if ts else 'SIN TUTORIAL'),'investigacion':investigations.get(row['key'],{}),'evidencia_documental':[{'status':t.get('verification_status','unverified'),'source':t['src'],'evidence':t.get('evidence',[])} for t in ts],'prueba_emulada':'SIN PRUEBA PROPIA CERTIFICADA','prueba_fisica':'PENDIENTE / SIN EVIDENCIA','proxima_accion':nextstep})
    result.sort(key=lambda r:(0 if r['estado_documental']=='TUTORIAL DOCUMENTAL' else 1 if r['estado_documental']=='REFERENCIA LOCALIZADA' else 2,-(r['instalaciones_hub'] or 0),norm(r['firmware'])))
    known={norm(x['name']) for x in rows}
    return {'schema':2,'matrix_version':'0.7.0','fecha':snapshot['updated'],'total':len(rows),'estados':dict(collections.Counter(r['estado_documental'] for r in result)),'fuera_catalogo':[t['firmware'] for t in index['tutorials'] if norm(t['firmware']) not in known],'referencias_fuera_catalogo':[lead_fields(row)[0] for row in index['extra_leads'] if lead_fields(row)[0] and norm(lead_fields(row)[0]) not in known],'metodo':'Cruce por nombre exacto ignorando mayúsculas y espacios. No certifica identidad de forks ni vigencia de controles. Enlaces de proyecto no equivalen a manual. Sin prueba física.','filas':result}
def render(d,index,version):
    e=lambda s:html.escape(str(s),quote=True)
    def link(u,label): return f'<a href="{e(u)}" target="_blank" rel="noopener">{e(label)}</a>' if safe_url(u) else '—'
    out=['<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>FM1 PRACTICE · Auditoría documental</title><style>body{background:#101716;color:#eef5f3;font:16px system-ui;margin:0 auto;padding:16px;max-width:1250px}h1{font-size:clamp(1.5rem,4vw,2.2rem)}h2{color:#94e1d0}a{color:#91e3d1}small,.muted{color:#b8c7c4}details,section{background:#1a2423;border:1px solid #354643;border-radius:10px;padding:12px;margin:8px 0}summary{cursor:pointer;font-weight:700}input,select{font:inherit;background:#eaf5f2;color:#101716;padding:10px;max-width:100%;box-sizing:border-box;border-radius:6px}label{display:block;margin:6px 0}li{margin:8px 0}p{line-height:1.45}.toolbar{position:sticky;top:0;background:#101716;padding:8px 0;display:flex;gap:8px;flex-wrap:wrap} [hidden]{display:none!important} code{overflow-wrap:anywhere}</style></head><body>',f'<h1>FM1 PRACTICE !! · Cobertura v{e(version)}</h1>',f'<p>Instantánea {e(d["fecha"])} · {d["total"]} entradas · {len(index["tutorials"])} tutoriales en la base (incluye externos).</p>', '<p>'+ ' · '.join(f'{e(k)}: <b>{v}</b>' for k,v in d['estados'].items())+'</p>',f'<p class="muted">{e(d["metodo"])}</p>','<div class="toolbar"><label>Buscar <input id="q" type="search" placeholder="Firmware, autor, versión"></label><label>Estado <select id="s"><option value="">Todos</option><option>TUTORIAL DOCUMENTAL</option><option>REFERENCIA LOCALIZADA</option><option>PENDIENTE DE INVESTIGAR</option><option>DOCUMENTACION INSUFICIENTE</option><option>MANUAL NO LOCALIZADO</option><option>BLOQUEADO</option></select></label><p id="count" aria-live="polite"></p></div><h2>Inventario de todos los firmwares</h2>']
    for r in d['filas']:
        refs=''.join('<li>'+link(x['url'],x['description'])+(' · '+e(x['version']) if x.get('version') else '')+'</li>' for x in r['referencias'])
        out.append(f'<details class="firmware" data-state="{e(r["estado_documental"])}"><summary>{e(r["firmware"])} · {e(r["version_catalogo"])} · {e(r["estado_documental"])}</summary><p>{e(r["origen"])} · {e(r["repositorio"])} · {link(r["web"],"Proyecto")} · {link(r["emulador"],"Emulador anunciado")}</p><p>Instalaciones Hub: {e(r["instalaciones_hub"] if r["instalaciones_hub"] is not None else "No publicado")} · Versión: {e(r["coincidencia_version"])} · Prueba física: pendiente.</p><ul>{refs}</ul><p>{e(r["proxima_accion"])}</p></details>')
    out.append('<h2>Ejercicios de la base común</h2><p class="muted">Guías documentales. No se ha ensayado su ejecución en el firmware.</p>')
    for i,t in enumerate(index['tutorials'],1):
        out.append(f'<details class="exercise"><summary>EX-{i:03} · {e(t["firmware"])} — {e(t["goal"])}</summary><p>{e(t["ver"])} · {e(t["typ"])}</p><p>{e(t.get("summary",""))}</p><ol>'+''.join(f'<li>{e(x)}</li>' for x in t['steps'])+f'</ol><p><b>Resultado esperado:</b> {e(t.get("result","Consultar el ejercicio"))}</p><p><b>Precauciones:</b> {e(t["warning"])}</p><p>{link(t["src"],"Fuente original")} · Estado de prueba: NO EJECUTADA.</p></details>')
    out.append('<h2>Fuera de la instantánea</h2><p>Tutoriales conservados: '+e(', '.join(d['fuera_catalogo']))+'</p><p>Referencias: '+e(', '.join(d['referencias_fuera_catalogo']))+'</p><h2>Protocolo físico</h2><p>Identificar versión y chip; usar un proyecto desechable y una copia de seguridad. No instalar firmware ni cambiar bootloader para probar. Ensayar cada paso, registrar resultado, pantalla, audio, versión y fecha. Si un control difiere, detener y marcar discrepancia. Ver CSV de pruebas. Los resultados documentales y pruebas de navegador no sustituyen el equipo real.</p><script>const q=document.getElementById("q"),s=document.getElementById("s"),c=document.getElementById("count"),rows=[...document.querySelectorAll(".firmware")];function filter(){let n=0;for(const r of rows){r.hidden=!(r.textContent.toLowerCase().includes(q.value.toLowerCase().trim())&&(!s.value||s.value===r.dataset.state));if(!r.hidden)n++}c.textContent=n+" fichas visibles"}q.addEventListener("input",filter);s.addEventListener("change",filter);filter()</script></body></html>')
    return ''.join(out)
def main():
    p=argparse.ArgumentParser();p.add_argument('--catalogue',type=Path,required=True);p.add_argument('--index',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--version',default='0.7.0');p.add_argument('--investigations',type=Path);a=p.parse_args();s=json.loads(a.catalogue.read_text());i=json.loads(a.index.read_text());d=build(s,i,json.loads(a.investigations.read_text()) if a.investigations else None);a.out.mkdir(parents=True,exist_ok=True)
    base='FM1-PRACTICE-COBERTURA-v'+a.version; h=a.out/(base+'.html'); h.write_text(render(d,i,a.version),encoding='utf-8');j=a.out/'coverage.json';j.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');
    csvpath=a.out/'cobertura.csv'
    with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(d['filas'][0]),delimiter=';');w.writeheader();w.writerows({**r,'referencias':json.dumps(r['referencias'],ensure_ascii=False)} for r in d['filas'])
    pp=a.out/'pruebas-fisicas.csv'
    with pp.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';');w.writerow(['ID','Firmware','Versión documental','Objetivo','Paso','Acción','Resultado esperado final','Estado','Versión probada','Chip','Fecha','Evidencia','Observaciones']);
        for n,t in enumerate(i['tutorials'],1):
            for m,step in enumerate(t['steps'],1):w.writerow([f'EX-{n:03}-{m:02}',t['firmware'],t['ver'],t['goal'],m,step,t.get('result',''),'NO EJECUTADA','','','','',''])
    z=a.out/(base+'.zip');
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for file in [h,j,csvpath,pp,a.index]:f.write(file,file.name)
    with zipfile.ZipFile(z) as f:assert f.testzip() is None
    print(json.dumps({'total':d['total'],'estados':d['estados'],'tutoriales':len(i['tutorials']),'fuera':d['fuera_catalogo'],'pasos':sum(len(t['steps']) for t in i['tutorials'])},ensure_ascii=False))
if __name__=='__main__':main()

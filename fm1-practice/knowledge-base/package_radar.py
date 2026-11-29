#!/usr/bin/env python3
"""Generate a versioned offline radar from the central, attributed metadata snapshot."""
import argparse,datetime as dt,html,json,re,zipfile
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
TEMPLATE=ROOT/'radar'/'FM1-FIRMWARE-RADAR-v1.3.html'
def esc(v):return html.escape(str(v if v is not None else ''),quote=True)
def safe(v):
    if not isinstance(v,str):return ''
    p=urlparse(v);return v if p.scheme=='https' and p.netloc and not p.username and not p.password else ''
def fmt(v):return '—' if v is None else f'{v:,}'.replace(',','.') if isinstance(v,int) else str(v).replace('.',',')
def link(v,label):return '<a href="'+esc(safe(v))+'" target="_blank" rel="noopener noreferrer">'+esc(label)+' ↗</a>' if safe(v) else ''
def snapshot_rows(snapshot,history):
    if snapshot.get('schema')!=1 or not isinstance(snapshot.get('hub_rows'),list) or not snapshot['hub_rows'] or not isinstance(snapshot.get('external_rows'),list):raise ValueError('invalid snapshot')
    hist={r['key']:r for r in history['hub_rows']+history['external_rows'] if r.get('rating') is not None}
    seen=set();rows=[]
    for r in snapshot['hub_rows']+snapshot['external_rows']:
        r=dict(r);key=r['key']
        if key in seen:raise ValueError('duplicate catalog key '+key)
        seen.add(key);old=hist.get(key)
        if r.get('rating') is None and old and old.get('name','').casefold()==r.get('name','').casefold():
            r['rating']=old['rating'];r['votes']=old.get('votes');r['ratingDate']=history['updated'];r['ratingHistorical']=True
        elif r.get('rating') is not None:
            r['ratingDate']=snapshot['updated'];r['ratingHistorical']=False
        rows.append(r)
    return rows

def card(r):
    name=esc(r['name']);author=esc(r.get('author') or 'Autor no indicado');i=safe(r.get('image'))
    image='<img alt="Imagen de '+name+'" class="synth-thumb" decoding="async" loading="lazy" hidden referrerpolicy="no-referrer" onerror="this.remove()" onload="this.hidden=false" src="'+esc(i)+'"/>' if i else ''
    rating='★ '+fmt(r['rating']) if r.get('rating') is not None else '—'
    note=(fmt(r.get('votes'))+' votos' if r.get('votes') is not None else 'Votos no publicados')+(' · Hist. '+r['ratingDate'] if r.get('ratingHistorical') else '')
    return '<article class="fw"><div class="fwtop"><div class="fwidentity">'+image+'<div class="fwname"><h3>'+name+'</h3><div class="sub">'+author+'</div></div></div></div><div><span class="version">'+esc(r.get('version') or 'Sin versión')+'</span> · <small>'+esc(r.get('dateType','Release'))+' '+esc(r.get('date') or '—')+'</small></div><div><span class="tag">'+esc(r.get('kind','Otros'))+'</span> <span class="tag">'+esc(r['src'])+'</span></div><p class="desc">'+esc(r.get('desc',''))+'</p><div class="stats"><div><b>'+fmt(r.get('installs'))+'</b><small>Instalaciones Hub</small></div><div><b class="rating">'+rating+'</b><small>'+esc(note)+'</small></div><div><b>'+fmt(r.get('stars'))+'</b><small>Estrellas GitHub</small></div></div><div class="dl">Descargas GitHub: —</div><div class="links">'+link(r.get('release') or r.get('url'),'Release / proyecto')+link(r.get('play'),'Emulador')+link(r.get('editor'),'Editor')+'</div></article>'
def rank(rows,key):
    candidates=[r for r in rows if r.get(key) not in ('',None) and (key!='rating' or (r.get('votes') or 0)>=10)]
    candidates.sort(key=lambda r:(r[key],r.get('votes') or 0),reverse=True)
    return ''.join('<div class="rankline"><small>'+str(i+1).zfill(2)+'</small><span>'+esc(r['name'])+'</span><b>'+('★ '+fmt(r[key])+' ('+fmt(r.get('votes'))+')' if key=='rating' else fmt(r[key]))+'</b></div>' for i,r in enumerate(candidates[:5])) or '<p>Sin datos disponibles.</p>'
def replace_block(s,start,end,body):
    a=s.index(start)+len(start);b=s.index(end,a);return s[:a]+body+s[b:]
def package(template,snapshot,history,version):
    rows=snapshot_rows(snapshot,history);s=template.replace('v1.3','v'+version).replace('V1.3','V'+version)
    serialized=json.dumps(rows,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e')
    s=replace_block(s,'<script id="seed" type="application/json">','</script>',serialized)
    s=replace_block(s,'<div class="cards" id="content">','</div><button class="hide" id="more">',''.join(card(r) for r in rows))
    # Numeric summaries are rendered in static HTML too; JS recalculates on filter/refresh.
    latest=dt.date.fromisoformat(snapshot['updated']);recent=sum(1 for r in rows if r.get('date') and (latest-dt.timedelta(days=6)).isoformat()<=r['date']<=latest.isoformat())
    for k,v in {'total':len(rows),'installs':sum(r.get('installs') or 0 for r in rows),'rated':sum(r.get('rating') is not None for r in rows),'recent':recent}.items():s=re.sub(r'(<strong id="'+k+r'">).*?(</strong>)',lambda m:m[1]+fmt(v)+m[2],s,count=1)
    s=re.sub(r'(<div class="status" id="result">).*?(</div>)',lambda m:m[1]+str(len(rows))+' resultados · '+str(len(rows))+' visibles · — dato no disponible'+m[2],s,count=1)
    for k,key in [('topi','installs'),('topr','rating'),('topd','date')]:
        pattern=r'(<div id="'+k+r'">).*?(</div></div>)(?=<div class="rank"|</section>)'
        # Rankings are nested divs. Match the closing of ranking card without rewriting the rest.
        pattern=r'(<div id="'+k+r'">).*?(</div></div>)(?=<div class="rank"|</section>)'
        s,n=re.subn(pattern,lambda m:m[1]+rank(rows,key)+m[2],s,count=1,flags=re.S)
    status='Catálogo incluido: '+snapshot['updated']+' · '+str(len(snapshot['hub_rows']))+' Hub y '+str(len(snapshot['external_rows']))+' externas. Estado Hub: '+str(snapshot.get('status',{}).get('hub','no disponible'))+'. Disponible sin conexión. Las valoraciones históricas se identifican con su fecha.'
    s=re.sub(r'(<p class="notice" id="syncstatus" role="status">).*?(</p>)',lambda m:m[1]+esc(status)+m[2],s,count=1,flags=re.S)
    s=s.replace('MEJOR VALORADOS · ≥ 10 VOTOS','MEJOR VALORADOS · ≥ 10 VOTOS · HISTÓRICOS SI INDICADO')
    s=s.replace("${r.votes==null?'Votos no publicados':fmt(r.votes)+' votos'}", "${r.votes==null?'Votos no publicados':fmt(r.votes)+' votos'}${r.ratingHistorical?' · Hist. '+esc(r.ratingDate):''}")
    s=s.replace('${stars(r)} (${fmt(r.votes)})</td>',"${stars(r)} (${fmt(r.votes)})${r.ratingHistorical?' · Hist. '+esc(r.ratingDate):''}</td>")
    s=s.replace("fmt(r.rating)+' ('+fmt(r.votes)+')'","fmt(r.rating)+' ('+fmt(r.votes)+')'+(r.ratingHistorical?' · hist. '+esc(r.ratingDate):'')")
    # preserve distinct firmware identities, not just normalized names; keep historical metrics explicitly dated
    a=s.index('function merge(){');b=s.index('function downloadValue',a)
    s=s[:a]+'''function merge(){let h=Array.isArray(hubCache?.rows)&&hubCache.rows.length?hubCache.rows:seed.filter(x=>x.src==='Hub');let e=Array.isArray(extCache?.rows)?extCache.rows:seed.filter(x=>x.src!=='Hub');let seen=new Set;rows=[...h,...e].filter(x=>x.key&&!seen.has(x.key)&&seen.add(x.key));let prev=$('kind').value;$('kind').innerHTML='<option value="">Todas las categorías</option>'+[...new Set(rows.map(x=>x.kind))].sort().map(k=>`<option>${esc(k)}</option>`).join('');$('kind').value=prev;render();}
'''+s[b:]
    a=s.index('async function sync(){');b=s.index('async function getDownloads',a)
    s=s[:a]+'''async function sync(){ $('sync').disabled=true;try{let d=await fetchJSON(SHARED+'?t='+Date.now());if(d.schema!==1||!Array.isArray(d.hub_rows)||!d.hub_rows.length||!Array.isArray(d.external_rows)||typeof d.updated!=='string')throw Error('Instantánea no válida');if(!d.hub_rows.every(x=>x.name&&x.key&&x.src==='Hub'))throw Error('Fichas Hub no válidas');let hist=new Map(seed.filter(x=>x.ratingHistorical&&x.rating!=null).map(x=>[x.key,x]));let enrich=x=>{let p=hist.get(x.key);return x.rating==null&&p&&norm(x.name)===norm(p.name)?{...x,rating:p.rating,votes:p.votes,ratingDate:p.ratingDate,ratingHistorical:true}:x};hubCache={rows:d.hub_rows.map(enrich),updated:d.updated,at:Date.now(),status:d.status};extCache={rows:d.external_rows.map(enrich),at:Date.now()};put('fmradar-shared-hub-v14',hubCache);put('fmradar-shared-ext-v14',extCache);merge();$('syncstatus').textContent='GitHub · fecha de datos '+d.updated+' · '+d.hub_rows.length+' Hub / '+d.external_rows.length+' externas · '+(d.status?.hub==='ok'?'Hub sincronizado':'Últimos datos conservados; '+String(d.status?.hub||'estado no disponible'))+'. Las valoraciones históricas mantienen su fecha.';}catch(e){$('syncstatus').textContent='Catálogo compartido no accesible ('+e.message+'). Se mantienen las fichas disponibles; pulsa Actualizar catálogo para reintentar.'}finally{$('sync').disabled=false;}}
'''+s[b:]
    s=s.replace('fmradar-shared-hub-v13','fmradar-shared-hub-v14').replace('fmradar-shared-ext-v13','fmradar-shared-ext-v14')
    # Ignore stale cached snapshots that predate the bundled one; keep only matching cache pair.
    line="const num=v=>";idx=s.index(line);s=s[:idx]+f"if(!hubCache?.updated||hubCache.updated<{json.dumps(snapshot['updated'])}){{hubCache=null;extCache=null;}}\n"+s[idx:]
    return s,rows

def main():
    p=argparse.ArgumentParser();p.add_argument('--template',type=Path,default=TEMPLATE);p.add_argument('--snapshot',type=Path,default=ROOT/'catalogue/latest.json');p.add_argument('--history',type=Path,default=ROOT/'catalogue/seed.json');p.add_argument('--out',type=Path,required=True);p.add_argument('--version',required=True);a=p.parse_args()
    if not re.fullmatch(r'[0-9A-Za-z][0-9A-Za-z._-]{0,63}',a.version):raise ValueError('unsafe version')
    s,rows=package(a.template.read_text(),json.loads(a.snapshot.read_text()),json.loads(a.history.read_text()),a.version);a.out.mkdir(parents=True,exist_ok=True);name='FM1-FIRMWARE-RADAR-v'+a.version;hp=a.out/(name+'.html');zp=a.out/(name+'.zip');hp.write_text(s,encoding='utf-8')
    with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:z.write(hp,hp.name)
    with zipfile.ZipFile(zp) as z:assert z.testzip() is None
    print(json.dumps({'rows':len(rows),'historical_ratings':sum(bool(r.get('ratingHistorical')) for r in rows),'zip':str(zp)}))
if __name__=='__main__':main()

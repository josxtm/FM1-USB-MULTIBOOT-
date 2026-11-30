#!/usr/bin/env python3
"""Integrate a reviewed knowledge index into an authorised local FM1 UNICO archive.
Only the active manual page and the new embedded module change. No private files uploaded.
"""
import argparse,base64,gzip,hashlib,html,json,re,unicodedata,zipfile
from pathlib import Path
from urllib.parse import urlparse
BUNDLE=re.compile(r'(<script\b[^>]*\bid\s*=\s*["\']bundle["\'][^>]*>)(.*?)(</script\s*>)',re.I|re.S)
REGISTRY=re.compile(r'(\b(?:const|let|var)\s+names\s*=\s*\{)(.*?)(\}\s*;)',re.S)
ARTICLE=re.compile(r'(<article\b[^>]*\bdata-fw\s*=\s*["\']\d+["\'][^>]*>\s*<div\b[^>]*>\s*<h2\b[^>]*>)(.*?)(</h2>)',re.I|re.S)
PAGE='FM1-PRACTICE-KNOWLEDGE-BASE'; MARKER='data-fm1-kb-link'; TITLE='Base de conocimiento / tutoriales'
def sha(b):return hashlib.sha256(b).hexdigest()
def index_fingerprint(index):
    return sha(json.dumps(index,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8'))
def enc(s):return base64.b64encode(gzip.compress(s.encode('utf-8'),mtime=0)).decode('ascii')
def dec(s):return gzip.decompress(base64.b64decode(s,validate=True)).decode('utf-8')
def plain(s):return html.unescape(re.sub(r'<[^>]*>','',s)).strip()
def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def anchor(n):return 'kb-'+sha(norm(n).encode())[:16]
def safe(u):
    if not isinstance(u,str):return ''
    p=urlparse(u);return u if p.scheme in ('http','https') and p.netloc and not p.username and not p.password else ''
def esc(s):return html.escape(str(s),quote=True)
def link(u,label):return '<a href="'+esc(safe(u))+'" target="_blank" rel="noopener noreferrer">'+esc(label)+' ↗</a>' if safe(u) else ''
def groups(index):
    if index.get('schema')!=1 or not isinstance(index.get('tutorials'),list):raise ValueError('invalid index schema')
    if index.get('app') not in (None,'practice'):raise ValueError('integrator accepts PRACTICE indexes only')
    g={};seen=set()
    for t in index['tutorials']:
        if t.get('targets') and not ({'practice','shared'} & set(t['targets'])):continue
        n=t['firmware']; k=(norm(n),norm(t['goal']),t.get('module',''))
        if k in seen:raise ValueError('duplicate tutorial identity: '+str(k))
        seen.add(k)
        if not isinstance(t['steps'],list) or not t['steps'] or not safe(t['src']):raise ValueError('invalid tutorial: '+n)
        g.setdefault(norm(n),{'name':n,'tutorials':[]})['tutorials'].append(t)
    return g

def module(index,version):
    g=groups(index)
    h=['<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FM1 PRACTICE · Base de conocimiento '+esc(version)+'</title><style>body{background:#10151b;color:#e6ecec;font:16px system-ui;margin:0 auto;padding:16px;max-width:1100px}h1,h2{color:#7ee0ca}a{color:#7ee0ca}article,details{border:1px solid #37444d;border-radius:9px;padding:13px;margin:12px 0;background:#182029}details details{background:#10151b}summary{font-weight:700;cursor:pointer}small{color:#afbdc7}li{margin:8px 0;line-height:1.45}p{line-height:1.5}input{box-sizing:border-box;padding:11px;width:100%;max-width:600px;font:inherit;background:#0e161c;color:inherit;border:1px solid #596872;border-radius:8px}.meta{font-size:14px;color:#a4b2bc}.warning{border-left:3px solid #ffcc77;padding-left:10px} [hidden]{display:none!important}</style></head><body><h1>FM1 PRACTICE !! · Base de conocimiento</h1><p>'+str(len(index['tutorials']))+' tutoriales propios · '+str(len(g))+' firmwares · versión '+esc(version)+'</p><p>Fuentes en su idioma original, explicaciones en español y prácticas propias. No equivale a un manual íntegro traducido ni a prueba física. La matriz documental y las prácticas anteriores se conservan en sus módulos.</p><label>Buscar por firmware o técnica <input id="kbsearch" type="search" placeholder="Skiff, secuenciador, filtro…"></label>']
    for k,v in sorted(g.items()):
        h+=['<article id="'+anchor(v['name'])+'" data-kb-firmware><h2>'+esc(v['name'])+'</h2><details><summary>Documentación y versión de referencia</summary>']
        refs=set()
        for t in v['tutorials']:
            ref=(t['src'],t['ver'],t['typ'])
            if ref not in refs:
                refs.add(ref);h+=['<p>'+link(ref[0],'Documento original')+' · '+esc(ref[1])+' · '+esc(ref[2])+'</p>']
            for extra in t.get('extra',[]):
                if isinstance(extra,list) and len(extra)==2 and safe(extra[1]) and extra[1] not in {x[0] for x in refs}:
                    refs.add((extra[1],'',''));h+=['<p>'+link(extra[1],extra[0])+'</p>']
        h+=['</details><h3>Tutoriales prácticos</h3>']
        for t in v['tutorials']:
            h+=['<details data-kb-tutorial><summary>'+esc(t['goal'])+'</summary><p class="meta">'+esc(t['ver'])+' · '+esc(t['typ'])+' · '+esc(t.get('date',''))+'</p><p>'+esc(t.get('summary',''))+'</p><ol>']
            h+=['<li>'+esc(x)+'</li>' for x in t['steps']]
            h+=['</ol><p><b>Resultado esperado:</b> '+esc(t.get('result','Comprueba el comportamiento en el emulador o proyecto de prueba.'))+'</p><p class="warning"><b>Precauciones:</b> '+esc(t['warning'])+'</p><p>'+link(t['src'],'Fuente original')+'</p></details>']
        h+=['</article>']
    h+=['<details><summary>Saber más · Vocabulario técnico</summary><p><b>Step sequencer — secuenciador por pasos:</b> distribuye eventos musicales a lo largo de una cuadrícula temporal. <b>Parameter lock — bloqueo de parámetro:</b> modifica un ajuste solo en un paso concreto cuando el firmware lo permite. <b>Envelope — envolvente:</b> determina cómo cambia una magnitud sonora con el tiempo. <b>Preset — preajuste:</b> configuración de un sonido, no necesariamente de toda una composición. <b>Scene — escena:</b> conjunto de estados musicales recuperable en un directo, cuando el instrumento lo admite.</p></details><details><summary>Fuentes pendientes y trazabilidad</summary>']
    for lead in index.get('extra_leads',[]):
        if isinstance(lead,dict):n,u,st=lead['name'],lead['url'],lead['status']
        else:n,u,st=lead
        if isinstance(lead,dict) and lead.get('targets') and not ({'practice','shared'} & set(lead['targets'])):continue
        h+=['<p>'+esc(n)+' · '+link(u,'Referencia')+' · '+esc(st)+'</p>']
    for b in index.get('batches',[]):h+=['<p>'+esc(b.get('batch',''))+' · '+esc(b.get('limitations',''))+'</p>']
    h+=['</details><script>(function(){const q=document.getElementById("kbsearch");const items=Array.from(document.querySelectorAll("[data-kb-firmware]"));q.addEventListener("input",()=>{const v=q.value.toLowerCase();items.forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(v))});const hash=typeof __fmRoute!=="undefined"?__fmRoute.hash:location.hash;if(hash){const target=document.getElementById(hash.slice(1));if(target){target.querySelectorAll("[data-kb-tutorial]").forEach(x=>x.open=true);requestAnimationFrame(()=>target.scrollIntoView({block:"start"}))}}})();</script></body></html>']
    # Store a full canonical index fingerprint, including conflicts and metadata.
    marker='<meta name="fm1-kb-index-sha256" content="'+index_fingerprint(index)+'">'
    return ''.join(h).replace('</head>',marker+'</head>',1)

def integrate(text,index,version,manual=None):
    m=BUNDLE.search(text);r=REGISTRY.search(text)
    if not m:raise ValueError('Unsupported UNICO format: bundle not found; do not modify master')
    if not r and 'Object.keys(B.pages)' not in text:raise ValueError('Unsupported UNICO navigation: no names registry or dynamic pages menu')
    data=json.loads(m.group(2));pages=data.get('pages')
    if not isinstance(pages,dict) or not pages:raise ValueError('missing compressed pages')
    page=PAGE+'-v'+version+'.html'
    original=dict(pages); g=groups(index); mod=module(index,version)
    if page in pages and dec(pages[page])!=mod:raise ValueError('versioned knowledge page already exists and differs; do not overwrite it')
    if not manual and r:
        matches=re.findall(r'["\'](FM1-PRACTICE-TUTORIALES-[^"\']+\.html)["\']\s*:',r.group(2))
        if len(matches)==1:manual=matches[0]
        elif len(matches)>1:raise ValueError('multiple active manual pages; pass --manual after inspection')
    if not manual and not r:
        # The compact UNICO shell names its active tutorial page in links.manual.
        matches=re.findall(r'\bmanual\s*:\s*path\(\s*["\']([^"\']+)["\']\s*\)',text)
        candidates=['FM1-PRACTICE-'+name+'.html' for name in dict.fromkeys(matches)]
        candidates=[name for name in candidates if name in pages]
        if len(candidates)==1:manual=candidates[0]
        elif len(candidates)>1:raise ValueError('multiple active tutorial pages; pass --manual with the exact embedded page')
        else:raise ValueError('dynamic UNICO manual not identified; pass --manual with the exact embedded page')
    if manual and manual not in pages:raise ValueError('active manual page not in bundle')
    linked=[]; added=0
    if manual:
        t=dec(pages[manual]);
        # Only remove our previous link blocks, preserving the original content and existing tasks.
        baseline=re.sub(r'<p\b[^>]*\bdata-fm1-kb-link="1"[^>]*>.*?</p>','',t,flags=re.S)
        def patch(a):
            nonlocal added
            name=plain(a.group(2));k=norm(name)
            if k not in g:return a.group(0)
            linked.append(name);added+=1
            return a.group(0)+'<p '+MARKER+'="1"><a href="'+page+'#'+anchor(g[k]['name'])+'">Base de conocimiento · '+str(len(g[k]['tutorials']))+' tutorial(es) y fuentes ↗</a></p>'
        patched=ARTICLE.sub(patch,baseline)
        if patched!=t:pages[manual]=enc(patched)
        if re.sub(r'<p\b[^>]*\bdata-fm1-kb-link="1"[^>]*>.*?</p>','',patched,flags=re.S)!=baseline:raise AssertionError('manual preservation failed')
    pages[page]=enc(mod)
    # update dropdown registry only; keep navigation and all legacy data untouched
    changed=text
    if r:
        reg=r.group(2)
        if not re.search(r'["\']'+re.escape(page)+r'["\']\s*:',reg):
            reg=reg.rstrip();reg+=('' if not reg or reg.endswith(',') else ',')+json.dumps(page)+':'+json.dumps(TITLE,ensure_ascii=False)
        changed=text[:r.start(2)]+reg+text[r.end(2):]
    m2=BUNDLE.search(changed);changed=changed[:m2.start(2)]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+changed[m2.end(2):]
    result=json.loads(BUNDLE.search(changed).group(2)); assert result['pages'][page]==pages[page]
    unchanged=[n for n,p in original.items() if n!=manual and result['pages'].get(n)==p]
    expected=[n for n in original if n!=manual]
    if len(unchanged)!=len(expected):raise AssertionError('legacy embedded pages changed')
    for k,v in data.items():
        if k!='pages' and result[k]!=v:raise AssertionError('legacy assets changed')
    if dec(result['pages'][page])!=mod:raise AssertionError('module decode failed')
    return changed,{'manual_page':manual,'links':added,'linked_firmwares':sorted(linked),'unmatched_firmwares':sorted(v['name'] for k,v in g.items() if k not in {norm(n) for n in linked}),'tutorials':len(index['tutorials']),'unchanged_embedded_pages':len(unchanged),'shared_assets':len(data.get('shared',{})),'embedded_files':len(data.get('files',{})),'integration_mode':'new offline module with exact-name per-firmware links; no overwrite of existing manual steps'}
def already_integrated(text,index,manual=None):
    """Only skip if the exact current index and active links reproduce the master."""
    match=BUNDLE.search(text)
    if not match:return None
    data=json.loads(match.group(2))
    pages=data.get('pages')
    if not isinstance(pages,dict):return None
    expected=index_fingerprint(index)
    for name in sorted(pages):
        candidate=re.fullmatch(re.escape(PAGE)+r'-v([0-9A-Za-z][0-9A-Za-z._-]{0,63})\.html',name)
        if not candidate:continue
        version=candidate.group(1)
        marker='<meta name="fm1-kb-index-sha256" content="'+expected+'">'
        if marker not in dec(pages[name]):continue
        # The marker is not sufficient: verify rendered contents and active links.
        if dec(pages[name])!=module(index,version):continue
        rebuilt,report=integrate(text,index,version,manual)
        if rebuilt==text:return {'version':version,'index_canonical_sha256':expected,
                                 'manual_page':report['manual_page']}
    return None

def main():
    p=argparse.ArgumentParser();p.add_argument('--master',required=True,type=Path);p.add_argument('--index',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--version',required=True);p.add_argument('--entry');p.add_argument('--manual');p.add_argument('--skip-unchanged',action='store_true');p.add_argument('--single-html',action='store_true');a=p.parse_args()
    if not re.fullmatch(r'[0-9A-Za-z][0-9A-Za-z._-]{0,63}',a.version):raise ValueError('invalid version')
    data=json.loads(a.index.read_text(encoding='utf-8-sig'));a.out.mkdir(parents=True,exist_ok=True)
    if a.master.suffix.lower()=='.zip':
        with zipfile.ZipFile(a.master) as z:
            if z.testzip() is not None:raise ValueError('bad master archive')
            options=[n for n in z.namelist() if re.search(r'(^|/)FM1-PRACTICE-UNICO-.*\.html$',n,re.I)]
            if a.entry and a.entry in options:entry=a.entry
            elif not a.entry and len(options)==1:entry=options[0]
            else:raise ValueError('select exact --entry; found '+str(options))
            raw=z.read(entry)
    else:raw=a.master.read_bytes();entry=a.master.name
    text=raw.decode('utf-8-sig')
    if a.skip_unchanged:
        existing=already_integrated(text,data,a.manual)
        if existing:
            print(json.dumps({'status':'unchanged','generated':False,**existing},ensure_ascii=False))
            return
    result,report=integrate(text,data,a.version,a.manual)
    name='FM1-PRACTICE-UNICO-v'+a.version
    hp=a.out/(name+'.html');zp=a.out/(name+'.zip')
    rp=a.out/('INFORME-INTEGRACION-v'+a.version+'.json')
    if hp.exists() or zp.exists() or (a.single_html and rp.exists()):raise FileExistsError('do not overwrite a release')
    hp.write_text(result,encoding='utf-8');report.update(base=a.master.name,base_entry=entry,base_sha256=sha(a.master.read_bytes()),html_sha256=sha(hp.read_bytes()),index_sha256=sha(a.index.read_bytes()),version=a.version,physical_validation=False)
    report.update(status='generated',generated=True,index_canonical_sha256=index_fingerprint(data))
    report_bytes=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
    with zipfile.ZipFile(zp,'x',zipfile.ZIP_DEFLATED) as z:
        z.write(hp,hp.name)
        if not a.single_html:z.writestr(rp.name,report_bytes)
    if a.single_html:
        with rp.open('x',encoding='utf-8') as stream:stream.write(report_bytes)
    with zipfile.ZipFile(zp) as z:
        if z.testzip() is not None:raise AssertionError('ZIP CRC failure')
        if a.single_html and z.namelist()!=[hp.name]:raise AssertionError('single HTML ZIP contract')
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()


"""17C transport adapter for 304–306; evaluation and private transfer are separate."""
from collections import Counter
import hashlib
from html import escape
import json
from pathlib import Path
import sys

WAV_SHA='654072d29d8ddb13bae9d8d3cdef43ca1e7e25b1ff5a9273b72bfe8a513db94c'
REF_SHA='2bb7224d54d6795a5dfcc7b9487bdbd7bfc2686099986b7a1b964f5d5d19301d'

def upstream(root):
    root=Path(root).resolve()
    for f in ('phase17b-dotjav','phase16m'):
        sys.path.insert(0,str(root/f))
    import expand
    from phase17b import scores
    return expand,scores

def read(p):
    return json.loads(Path(p).read_bytes())

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def write(p,d):
    with Path(p).open('x') as out:
        print(json.dumps(d,sort_keys=True,allow_nan=False),file=out)

def seal(root,wav,captures,out):
    expand,_=upstream(root)
    wav,captures,out=map(Path,(wav,captures,out))
    out.mkdir(exist_ok=False)
    if digest(wav)!=WAV_SHA:
        raise ValueError('Input not the first frozen WAV')
    fs,x,_=expand.read_wave(wav)
    duration=len(x)/fs
    clock={}
    for m in ('bp','det'):
        src=captures/f'{m}.json'
        rows=expand.rows_for(wav,src,duration)
        clock[m]=expand.v304.clock(x,fs,[r[1] for r in rows])
        for band in expand.BANDS:
            s=expand.extract(wav,captures/'bp.json',wav,src,band)
            # Even when the clock fails, retain physical notes for timing-only evaluation.
            s['stock']=[r for r in rows if expand.BANDS[band][0]<=r[0]<=expand.BANDS[band][1]]
            raw=read(src)
            key='notes' if m=='bp' else 'grouped'
            s.update(model=m,stock_total=len(raw[key]),outside_physical=len(raw[key])-len(rows),
                     drums_unscored=len(raw['drums_route']) if 'drums_route' in raw else None)
            write(out/f'{m}-{band}.json',s)
    write(out/'clocks.json',clock)
    names=['clocks.json']+[f'{m}-{b}.json' for m in ('bp','det') for b in expand.BANDS]
    write(out/'integrity.json',{name:digest(out/name) for name in names})

def ratios(tp,fp,fn):
    return {'tp':tp,'fp':fp,'fn':fn,'precision':tp/(tp+fp) if tp+fp else None,
            'recall':tp/(tp+fn) if tp+fn else None}

def evaluate(root,saved,ref,private):
    expand,scores=upstream(root)
    saved,ref,private=map(Path,(saved,ref,private))
    checks=read(saved/'integrity.json')
    names={'clocks.json'} | {f'{m}-{b}.json' for m in ('bp','det') for b in expand.BANDS}
    if set(checks)!=names or any(digest(saved/f)!=h for f,h in checks.items()):
        raise ValueError('A seal is missing or changed; reference not opened')
    sealed={k:read(saved/k) for k in names if k!='clocks.json'}
    if any(v['target_wave_sha256']!=WAV_SHA for v in sealed.values()):
        raise ValueError('Seal is not tied to the frozen WAV')
    if digest(ref)!=REF_SHA:
        raise ValueError('Reference hash changed')
    truth=read(ref)
    expected=truth['bpm']
    accepted=[]
    out={'confidence':None,'selection':'BLOCKED_FOR_SELECTION','clock':read(saved/'clocks.json'),
         'reference_bpm':expected,'sha256_seals':checks,'reference_sha256':REF_SHA,'wav_sha256':WAV_SHA,'arms':{}}
    for model in ('bp','det'):
        for role,band in expand.BANDS.items():
            s=sealed[f'{model}-{role}.json']; r=truth['roles'][role]; stock=s['stock']
            dst=out['arms'][f'{model}-{role}']={k:s[k] for k in ('stock_total','outside_physical','drums_unscored')}
            for title,full in [('attack',False),('complete_command',True)]:
                ids,amb=scores(r,stock,full)
                dst[title]={**ratios(len(ids),len(stock)-len(ids),len(r)-len(ids)),'multi_candidate_reference_rows':amb}
            duration=s['frames']/s['sample_rate']
            r_bars,r_bad,r_status=expand.project(r,band,expected,duration,1/s['sample_rate'])
            if len(r_bars)!=8 or r_bad or r_status.get('tail',0):
                raise ValueError('Reference bars are not complete/on-grid')
            valid_clock=s['state']=='DIAGNOSTIC' and s['clock']['bpm']==expected
            dst['grid_state']='COMPARABLE' if valid_clock else 'ABSTAIN_CLOCK'
            if valid_clock:
                ref_grid=expand.signatures(r_bars,8,0)
                obs_grid=expand.signatures(s['bars'],8,0)
                tp=sum((ref_grid&obs_grid).values())
                dst['grid']={**ratios(tp,sum((obs_grid-ref_grid).values()),sum((ref_grid-obs_grid).values())),
                    'offgrid':s['stats'].get('offgrid',0),'duplicates':s['stats'].get('duplicate',0),
                    'ambiguous_bars':len(s['bad_bars']),'unassigned_tail':s['stats'].get('tail',0)}
            else:
                dst['grid']=None
            dst['patterns']={}
            for length in (1,2,4):
                counter=Counter()
                num_exact=0
                for pos in range(0,8-2*length+1,length):
                    a=expand.signatures(r_bars,length,pos)
                    b=expand.signatures(r_bars,length,pos+length)
                    if a!=b or sum(a.values())<2:
                        continue
                    counter['reference']+=1
                    if valid_clock and not set(range(pos,pos+2*length)).intersection(s['bad_bars']):
                        a0=expand.signatures(s['bars'],length,pos)
                        b0=expand.signatures(s['bars'],length,pos+length)
                        if a==a0==b0:
                            num_exact+=1
                            accepted.append((role,length,pos,sorted(a.elements()),model))
                info={'reference_pairs':counter['reference'],'exact_pairs':num_exact if valid_clock else None}
                if valid_clock:
                    shapes=Counter(t['shape'] for t in s['candidates'] if t['length']==length)
                    info.update(repeated=shapes['REPEATED'],partial=shapes['PARTIAL'],ambiguous=shapes['AMBIGUOUS'],
                                unconfirmed_repeated=shapes['REPEATED']-num_exact)
                dst['patterns'][str(16*length)]=info
    out['private_transfer']=manual(accepted,private,expected)
    return out

def manual(accepted,path,bpm):
    if not accepted:
        return {'eligible_distinct_grids':0,'delivered':False}
    motifs={}
    for role,bl,bar,steps,m in accepted:
        length=16*bl
        for period in (16,32):
            if period>=length or length%period:
                continue
            first=[(j,p) for j,p in steps if j<period]
            if sorted((j+v,p) for v in range(0,length,period) for j,p in first)==steps:
                length,steps=period,first
                break
        motifs.setdefault((role,length,tuple(steps)),[]).append((m,bar+25,bar+25+bl))
    sections=[]
    names=('Do','Do♯','Re','Re♯','Mi','Fa','Fa♯','Sol','Sol♯','La','La♯','Si')
    for (role,length,steps), evidence in sorted(motifs.items()):
        grid={i:[] for i in range(length)}
        for i,p in steps:
            grid[i].append(f'{names[p%12]}{p//12-1} (MIDI {p})')
        if any(len(v)>1 for v in grid.values()):
            continue  # Manual solo-note export only, never choose which note to drop.
        e=', '.join(f'{m}: {a} y {b}' for m,a,b in evidence)
        cells=''.join(f'<tr><td>{i+1}</td><td>{escape(" / ".join(grid[i]) or "—")}</td></tr>' for i in grid)
        sections.append(f'<section><h2>{escape(role)} · {length} pasos</h2><p>Inicio de las dos ocurrencias, compases desde 1: {escape(e)}.</p><table><tr><th>Paso</th><th>Nota</th></tr>{cells}</table></section>')
    if not sections:
        return {'eligible_distinct_grids':0,'delivered':False}
    with path.open('x') as out:
        out.write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                  '<title>FM1 · Práctica privada · 17C</title><style>body{font:18px system-ui;max-width:48rem;margin:2rem auto;padding:0 1rem}td,th{padding:.3rem 1rem;border-bottom:1px solid #bbb}</style>'
                  '<h1>FM1 · Práctica manual · 17C</h1>'
                  f'<p>Acid Techno WIP, Cyanomixer. Tempo verificado: {bpm} BPM, 4/4; división 1/16. '
                  'Introduce solo las casillas indicadas. Do4 = MIDI 60. No se recuperaron duración acústica, velocidad, timbre ni preset. '
                  'No es un importador ni una certificación en hardware. Las repeticiones de un mismo motivo se muestran en su período más corto validado.</p>'
                  +''.join(sections))
    return {'eligible_distinct_grids':len(sections),'delivered':False,'private_copy_generated':True}

if __name__=='__main__':
    mode,*args=sys.argv[1:]
    if mode=='seal':
        seal(*args)
    elif mode=='evaluate':
        print(json.dumps(evaluate(*args),sort_keys=True,allow_nan=False))
    else:
        raise ValueError('Use seal or evaluate')

"""Informe de linaje 303. El registro no selecciona ni exporta notas."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

STAGES = ('raw', 'repair', 'grouped')
LINK = 'reconstructed and verified against stock'

def coords(row, stage):
    a,b = ('onset','end') if stage == 'grouped' else ('onset_original','end_original')
    return row['pitch'],row[a],row[b]

def unique(rows, key):
    result = {x[key]:x for x in rows}
    if len(result) != len(rows):
        raise ValueError(f'Identificador repetido: {key}')
    return result

def ledger(trace):
    """Solo entrada stock. No consulta, importa ni requiere referencias."""
    if any(trace[k] != LINK for k in ('repair_to_raw_identity','group_to_repair_identity')):
        raise ValueError('Sin paridad de linaje')
    raw = unique(trace['raw'],'raw_id')
    tokens = unique(trace['tokens'],'raw_id')
    rep = unique(trace['repair'],'repair_index')
    grouped = unique(trace['grouped'],'repair_index')
    by_raw = unique([x for x in rep.values() if not x['inserted']],'raw_id')
    ids = {x['candidate_id'] for w in trace['windows'] for x in w.get('candidates',[]) if x['outcome']=='inserted'}
    if set(raw) != set(tokens) or set(grouped)-set(rep) or set(by_raw)-set(raw):
        raise ValueError('Linaje incompleto')
    for rid,tok in tokens.items():
        rec = by_raw.get(rid)
        if tok['decision']=='discarded':
            if rec is not None or tok['discard_reason'] not in ('score_below_threshold','window_boundary'):
                raise ValueError('Descarte incoherente')
        elif tok['decision'] not in ('kept','direct_pass') or rec is None or rec['token_index']!=tok['token_index'] or rec['pitch']!=raw[rid]['pitch']:
            raise ValueError('Conservación incoherente')
    for i,r in rep.items():
        g=grouped.get(i)
        if r['inserted'] and (r['candidate_id'] not in ids or r['raw_id'] is not None):
            raise ValueError('Inserción sin procedencia')
        if g is not None and any(g[k]!=r[k] for k in ('pitch','raw_id','candidate_id')):
            raise ValueError('Agrupación sin procedencia')
    stock=[(int(p),a,b) for t in trace['stock_tracks'] if not t['is_drum'] for a,b,p,*_ in t['notes']]
    if stock!=[coords(x,'grouped') for x in trace['grouped']]:
        raise ValueError('Salida tonal distinta de stock')
    # Usa IDs reales, no proximidad. La salida stock no se genera desde el registro.
    variants = []
    for rid,r in raw.items():
        t=tokens[rid]
        q=by_raw.get(rid)
        g=None if q is None else grouped.get(q['repair_index'])
        variants.append({'raw_id':rid,'repair_index':None if q is None else q['repair_index'],
                         'raw':coords(r,'raw'),'repair':None if q is None else coords(q,'repair'),
                         'grouped':None if g is None else coords(g,'grouped'),
                         'reason':t['discard_reason'] or t['decision'],
                         'decision':'ABSTAIN','confidence':None})
    for i,q in rep.items():
        if q['inserted']:
            g=grouped.get(i)
            variants.append({'raw_id':None,'candidate_id':q['candidate_id'],'repair_index':i,
                             'raw':None,'repair':coords(q,'repair'),'grouped':None if g is None else coords(g,'grouped'),
                             'reason':'insertion','decision':'ABSTAIN','confidence':None})
    return variants

def near(row, ref):
    p,a,b = row
    return p==ref[0] and abs(a-ref[1])<=.05+1e-12

def eligible(row, ref, full):
    return near(row,ref) and (not full or abs(row[2]-ref[2])<=max(.05,.2*(ref[2]-ref[1]))+1e-12)

def match(graph, skip=None):
    owned={}
    def augment(i, seen):
        for j in graph[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owned or augment(owned[j],seen):
                owned[j]=i
                return True
        return False
    for i in range(len(graph)):
        if i!=skip:
            augment(i,set())
    return len(owned)

def classify(src, dst, v, ref, full, before, after, duration):
    a,b=v[src],v[dst]
    if src=='raw':
        if b is None: return v['reason']
        if a is None: return 'insertion'
    elif b is None: return 'group_removal'
    if a is None or b is None: return 'scope_or_competition'
    physical=lambda t: 0<=t[1]<t[2]<=duration
    if before!=after:
        return 'audio_support' if physical(a)!=physical(b) else 'evaluation_scope'
    if a==b: return 'scope_or_competition'
    obs=a if eligible(b,ref,full) else b
    start=not near(obs,ref)
    end=full and abs(obs[2]-ref[2]) > max(.05,.2*(ref[2]-ref[1]))+1e-12
    return {(True,True):'start_and_end',(True,False):'start',(False,True):'end'}.get((start,end),'scope_or_competition')

def summarize(trace, refs, tectonic):
    vs=ledger(trace)
    dur=trace['audio_duration']
    def scope(t):
        return not tectonic or .5<=t<dur-.5
    R=[r for r in refs if scope(r[1]) and (not tectonic or r[2]<=dur-.1)]
    excluded=[r for r in refs if r not in R]
    def in_scope(x):
        return (x is not None and all(math.isfinite(z) for z in x) and 0<=x[1]<x[2]<=dur and scope(x[1])
                and (not any(near(x,r) for r in excluded) or any(near(x,r) for r in R)))
    obs={s:{i for i,v in enumerate(vs) if in_scope(v[s])} for s in STAGES}
    out={'all_rows':{s:len(trace[s]) for s in STAGES},'scored_rows':{s:len(obs[s]) for s in STAGES},
         'raw_discard_reasons_global':dict(Counter(v['reason'] for v in vs if v['repair'] is None)),
         'insertion_outcomes_global':dict(Counter(c['outcome'] for w in trace['windows'] for c in w.get('candidates',[]) if c['slot'] is not None)),
         'kit_rows':sum(len(t['notes']) for t in trace['stock_tracks'] if t['is_drum']),
         'variant_rows':len(vs),'applied':0,'confidence':None,'selection':'BLOCKED_FOR_SELECTION'}
    for label,full in [('attack',False),('complete',True)]:
        gr={s:[sorted(i for i in obs[s] if eligible(vs[i][s],r,full)) for r in R] for s in STAGES}
        sets={}; result={}; graphs={}
        for s,g in gr.items():
            n=match(g)
            sets[s]={i for i in range(len(R)) if g[i] and match(g,skip=i)<n}
            graphs[s]={i for i in range(len(R)) if g[i]} # cualquier nodo con arista entra en algún óptimo, por intercambio
            result[s]={'tp':n,'fp':len(obs[s])-n,'fn':len(R)-n,'precision':n/len(obs[s]) if obs[s] else None,
                       'sensitivity':n/len(R),'f1':2*n/(len(R)+len(obs[s])),'certain':len(sets[s]),'possible':len(graphs[s])}
        for a,b in zip(STAGES,STAGES[1:]):
            record={}
            for name, changes, graph in [('lost',sets[a]-graphs[b],gr[a]),('gained',sets[b]-graphs[a],gr[b])]:
                count=Counter()
                for i in changes:
                    causes={classify(a,b,vs[j],R[i],full,j in obs[a],j in obs[b],dur) for j in graph[i]}
                    count[next(iter(causes)) if len(causes)==1 else 'ambiguous']+=1
                record[name]=dict(count)
            result[f'{a}_to_{b}']=record
        d={i for i in obs['raw'] if vs[i]['reason'] == 'score_below_threshold'}
        witnesses={j for row in gr['raw'] for j in row}
        result['score_discard_partition']={'with_any_reference_edge':len(d&witnesses),'no_reference_edge':len(d-witnesses)}
        out[label]=result
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bank',choices=('neon','tectonic'))
    parser.add_argument('trace',type=Path)
    parser.add_argument('reference',type=Path)
    args=parser.parse_args()
    t,r=args.trace.read_bytes(),args.reference.read_bytes()
    trace=json.loads(t)
    bank=args.bank
    expected_wav={'neon':'4dfc27d04fa2556a7dec29ac2bd3fa635b3efa9b0bcaffcb1bd66cf4f3b40bf7',
                  'tectonic':'61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8'}
    expected_ref={'neon':'8073541b405c2f5da4fe80e07b78fb6b6e7f334df7f9b00b4bf57b65597bf019',
                  'tectonic':'84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386'}
    if trace['wav_sha256'] != expected_wav[bank] or hashlib.sha256(r).hexdigest()!=expected_ref[bank]:
        raise ValueError('Identidad del banco no verificada')
    ref=json.loads(r)
    result=summarize(trace,[tuple(x[:3]) if isinstance(x,list) else (x['p'],x['on'],x['off']) for x in ref],bank=='tectonic')
    result['input']={'wav_sha256':expected_wav[bank],'ref_sha256':expected_ref[bank],'trace_sha256':hashlib.sha256(t).hexdigest()}
    if 'capture_resources' in trace:
        result['capture_resources']=trace['capture_resources']
    print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))

if __name__=='__main__':
    main()

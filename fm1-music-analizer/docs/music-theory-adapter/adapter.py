"""Read-only harmonic diagnostics for already-transcribed pitched MIDI events."""
import argparse, csv, hashlib, json, math, re
from collections import Counter, defaultdict
from pathlib import Path
from core.engine import load, recognize, transpose

CAT = Path(__file__).parent / 'core/catalog.json'
SHA = 'd9e08c1ff738dbce5a01c3ca750c952b1ad718483b292dd8dd468b33b669f424'

def catalogue():
    if hashlib.sha256(CAT.read_bytes()).hexdigest() != SHA:
        raise ValueError('Core catalogue hash mismatch')
    return load(CAT)

def read_events(path, pitch, start, end):
    if len({pitch,start,end}) != 3: raise ValueError('Three distinct column names required')
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = csv.DictReader(f)
        fields = rows.fieldnames or []
        if len(fields)!=len(set(fields)) or not {pitch,start,end} <= set(fields):
            raise ValueError('Missing or duplicated CSV columns')
        result=[]
        for i,row in enumerate(rows,2):
            if None in row or any(v is None for v in row.values()): raise ValueError(f'Row {i}: malformed CSV')
            try:
                if not re.fullmatch(r'\d+',row[pitch].strip()): raise ValueError()
                n=int(row[pitch]); a=float(row[start]); b=float(row[end])
                if not (0<=n<=127 and math.isfinite(a) and math.isfinite(b) and 0<=a<b): raise ValueError()
            except (TypeError, ValueError): raise ValueError(f'Row {i}: invalid MIDI or interval in seconds') from None
            result.append((n,a,b))
    return result

def analyze(events, min_seconds=.08):
    if not math.isfinite(min_seconds) or min_seconds<0: raise ValueError('Invalid minimum span')
    c=catalogue(); changes=defaultdict(Counter)
    for n,a,b in events:
        if type(n) is not int or not (0<=n<=127 and math.isfinite(a) and math.isfinite(b) and 0<=a<b): raise ValueError('Invalid event')
        changes[a][n]+=1; changes[b][n]-=1
    active=Counter(); spans=[]; support=[0.0]*12; cache={}; prev=None
    for t,delta in sorted(changes.items()):
        if prev is not None and t>prev and active:
            pcs=tuple(sorted({n%12 for n in active})); bass=min(active)%12
            for p in pcs: support[p]+=t-prev
            if spans and spans[-1]['end']==prev and spans[-1]['pitch_classes']==list(pcs) and spans[-1]['bass_pc']==bass:
                spans[-1]['end']=t
            else: spans.append({'start':prev,'end':t,'pitch_classes':list(pcs),'bass_pc':bass})
        active.update(delta); active=+active; prev=t
    for s in spans:
        pcs=tuple(s['pitch_classes']); eligible=len(pcs)>=3 and s['end']-s['start']>=min_seconds
        if eligible and pcs not in cache: cache[pcs]=recognize(c,pcs,'chords','exact')
        s['candidates']=cache.get(pcs,[]) if eligible else []
        s['status']='EXACT_SET_MATCH' if s['candidates'] else 'ABSTAIN'
        s['selected']=None; s['confidence']=None
    observed=[i for i,v in enumerate(support) if v>0]
    # Full-set scale compatibility only, no claim of tonic or ranked key.
    scales=recognize(c,observed,'scales','contains') if len(observed)>=5 else []
    return {'schema':1,'catalog_sha256':SHA,'status':'BLOCKED_FOR_SELECTION','confidence':None,'input_events':len(events),'min_span_seconds':min_seconds,'spans':spans,'pitch_class_duration_seconds':support,'compatible_scales':scales,'selected_key':None,'limitations':'Pitched events only. Exact simultaneous pitch-class sets; no audio inference, chord probability or tonal selection. Durations use union per pitch class.'}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('csv',type=Path); p.add_argument('--pitch',required=True); p.add_argument('--start',required=True); p.add_argument('--end',required=True); p.add_argument('--out',required=True,type=Path); p.add_argument('--min-seconds',type=float,default=.08); a=p.parse_args()
    if a.csv.resolve()==a.out.resolve(): p.error('Output must differ from input')
    events=read_events(a.csv,a.pitch,a.start,a.end); report=analyze(events,a.min_seconds); report['input_sha256']=hashlib.sha256(a.csv.read_bytes()).hexdigest()
    with a.out.open('x',encoding='utf-8') as f: json.dump(report,f,indent=2,ensure_ascii=False,allow_nan=False); f.write('\n')
if __name__=='__main__': main()

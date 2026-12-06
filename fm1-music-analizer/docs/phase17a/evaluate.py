"""307: abre referencias solo después de comprobar todos los sellos."""
import json
from pathlib import Path
import math
import sys
import numpy as np
from scipy.io import wavfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"phase16m"))
import assess
from runner import digest, MIX_SHA, load_stock
from separator import BANDS

def read(p):
    return json.loads(Path(p).read_bytes())

def ids(ref, notes, full):
    edges=[]
    for p,a,b in ref:
        ix=[i for i,(q,u,v) in enumerate(notes) if p==q and abs(u-a)<=.05+1e-12
            and (not full or abs(v-b)<=max(.05,.2*(b-a))+1e-12)]
        edges.append(sorted(ix,key=lambda i:(abs(notes[i][1]-a),abs(notes[i][2]-b),i)))
    found={}
    def match(i,seen):
        for j in edges[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in found or match(found[j],seen):
                found[j]=i
                return True
        return False
    for i in range(len(ref)):
        match(i,set())
    return set(found.values()),sum(len(e)>1 for e in edges)

def note_score(ref,notes,full):
    z,ambig=ids(ref,notes,full)
    return z,{"matched":len(z),"missed":len(ref)-len(z),"unmatched":len(notes)-len(z),
              "multi_candidate_reference_rows":ambig}

def si_sdr(x,ref):
    # No retardo ni ajuste independiente por canal. Centrado por canal y una ganancia conjunta.
    x=x.astype(np.float64)-x.mean(axis=0,dtype=np.float64)
    ref=ref.astype(np.float64)-ref.mean(axis=0,dtype=np.float64)
    powr=np.sum(ref**2)
    if powr<=0:
        return None
    projection=np.sum(x*ref)/powr*ref
    a,b=np.sum(projection**2),np.sum((x-projection)**2)
    return float(10*np.log10(a/b)) if a>0 and b>0 else None

def wav(path,expected,fmt):
    if digest(path)!=expected:
        raise ValueError("Identidad WAV no coincide")
    fs,x=wavfile.read(path)
    if fs!=44100 or x.shape!=(1344000,2) or x.dtype!=np.dtype(fmt) or not np.isfinite(x).all():
        raise ValueError("Realización no admitida")
    return x.astype(np.float32)/32768 if fmt=="int16" else x

def verify_seal(results):
    for line in (results/"seals.txt").read_text().splitlines():
        sha,path=line.split(maxsplit=1)
        if digest(path)!=sha:
            raise ValueError("Sello alterado después de inferencia")

def main(mix,results,truth,evidence):
    results,truth=Path(results),Path(truth)
    verify_seal(results)
    old=read(evidence)
    sep=read(results/"separation.json")
    original=results/"mix.json"
    if (sep["mix_sha256"]!=MIX_SHA or sep["group_sha256"]!=digest(original)
        or read(original)["flat_sha256"]!=old["arms"]["det-mix-grave"]["stock_sha256"]):
        raise ValueError("No corresponde a la inferencia congelada")
    x=wav(mix,MIX_SHA,"int16")
    original_groups,all_census=load_stock(original,len(x)/44100)
    stem_names={"grave":"04 Bass.wav","melodico":"06 Lead.wav"}
    out={"cut":307,"confidence":None,"selection":"BLOCKED_FOR_SELECTION",
         "baseline_stock_mix_matches_306":True,"baseline_mix_census":all_census,
         "separation":sep,"stock_reference_cut":306,"target":"MSI Windows x86-64 / Pascal SM 6.1",
         "tested_environment":"Linux x86-64 CPU, no prueba MSI física", "roles":{}}
    for role,base in BANDS.items():
        low,high=base
        r=[v for v in assess.reference(truth/"song.mid",role) if low<=v[0]<=high]
        def inband(notes):
            return [n for n in notes if low<=n[0]<=high]
        mixnotes=inband([n for group in original_groups for n in group])
        info={"reference":len(r),"state":"ABSTAIN_NO_GROUP"}
        out["roles"][role]=info
        for model in ("bp","det"):
            for arm,source in (("mix",role),("solo",role)):
                key=f"{model}-mix-{role}" if arm=="mix" else f"{model}-{role}-{role}"
                info[f"cut306_{model}_{arm}"]={k:old["arms"][key][k]["correct"] for k in ("attack","complete_command")}
        if role not in sep["roles"]:
            continue
        g=sep["roles"][role]
        selected=inband(original_groups[g])
        est=wav(results/"waves"/f"{role}.wav",sep["outputs"][role],"float32")
        det=read(results/f"{role}.json")
        if det["wav_sha256"]!=sep["outputs"][role]:
            raise ValueError("Detección sobre un WAV no sellado")
        flat=[n for group in det["tracks"] for n in group]
        phys=assess.expand.v304.physical(flat,len(x)/44100)
        e=inband(phys)
        info["separated_census"]={"tonal":len(flat),"kit":det["kit"],"out_of_support":len(flat)-len(phys),
                                  "out_of_band":len(phys)-len(e)}
        refwav=wav(truth/"stems"/stem_names[role],assess.WAV_SHA[role],"int16")
        original_score, estimate_score=si_sdr(x,refwav),si_sdr(est,refwav)
        delta=None if None in (original_score,estimate_score) else estimate_score-original_score
        info["SI_SDR_DB"]={"mix":original_score,"estimated":estimate_score,"delta":delta}
        for label,full in (("attack",False),("complete_command",True)):
            scored={label_:note_score(r,notes,full) for label_,notes in (("mix",mixnotes),("group",selected),("estimated",e))}
            a,b=scored["mix"][0],scored["estimated"][0]
            info[label]={k:d for k,(_,d) in scored.items()}
            info[label].update(gained_vs_stock_mix=len(b-a),lost_vs_stock_mix=len(a-b))
            if info[label]["mix"]["matched"]!=info["cut306_det_mix"][label]:
                raise ValueError("No se reproduce métrica de mezcla 306")
        a,c=info["attack"],info["complete_command"]
        info["state"]="NO_MUSICAL_GATE"
        if delta is not None and delta>=3 and c["gained_vs_stock_mix"]>=1 and not (
            a["lost_vs_stock_mix"] or c["lost_vs_stock_mix"] or
            a["estimated"]["unmatched"]>a["group"]["unmatched"] or
            c["estimated"]["unmatched"]>c["group"]["unmatched"]):
            info["state"]="PROMESA_NO_VALIDADA"
    out["resources"]={f.stem:dict(zip(("wall_seconds","process_peak_rss_kib"),map(float,f.read_text().split())))
                      for f in results.glob("*.time")}
    return out

if __name__=="__main__":
    print(json.dumps(main(*sys.argv[1:]),sort_keys=True,indent=2,allow_nan=False))

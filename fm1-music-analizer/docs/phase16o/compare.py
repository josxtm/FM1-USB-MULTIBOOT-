"""Corte 306: emite sellos privados; después evalúa y publica solo agregados."""
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase16m"))
import assess
import expand
from capture import verify, digest

BANDS = expand.BANDS
MODELS = ("bp", "det")

def read(path):
    return json.loads(Path(path).read_bytes())

def write(path, data):
    with Path(path).open("x") as f:
        print(json.dumps(data, sort_keys=True, allow_nan=False), file=f)

def stock_census(path, duration):
    s = read(path)
    rows = s["notes"] if "notes" in s else s["grouped"]
    return {
        "note_route": len(rows),
        "drum_route": len(s.get("drums_route", [])) if "grouped" in s else None,
        "outside_physical_rule":len(rows)-len(expand.v304.physical(
           [(r["pitch"],r["onset"],r["end"]) for r in rows],duration)),
    }

def seal(folder):
    folder = Path(folder)
    waves = {arm: folder/f"{arm}.wav" for arm in ("mix", *BANDS)}
    for arm,wav in waves.items():
        verify(wav, arm)
    fs, pcm, _ = expand.read_wave(waves["mix"])
    clocks = {}
    for model in MODELS:
        stock = folder/f"{model}-mix.json"
        clocks[model] = expand.v304.clock(pcm, fs, [r[1] for r in
            expand.rows_for(waves["mix"], stock, len(pcm)/fs)])
    # Contraste controlado respecto al corte 305, en el reloj inferido por BP de mezcla.
    # El reloj nativo de Dettato se informa aparte; no se selecciona por el MIDI.
    weight = folder/"bp-mix.json"
    for model in MODELS:
        for arm in waves:
            for band in BANDS if arm=="mix" else (arm,):
                wav, inp = waves[arm], folder/f"{model}-{arm}.json"
                view = expand.extract(waves["mix"], weight, wav, inp, band)
                view.update(arm=arm, model=model, census=stock_census(inp, len(pcm)/fs))
                write(folder/f"seal-{model}-{arm}-{band}.json", view)
    write(folder/"clocks.json", clocks)

def coverage(seal, mid):
    """Solo cobertura de comandos Bass/Lead en mezcla; no atribución de fuente."""
    if seal["target_wave_sha256"] != assess.MIX or seal["clock_wave_sha256"]!=assess.MIX:
        raise ValueError("Se requiere la mezcla exacta")
    if seal["state"]!="DIAGNOSTIC" or seal["clock"]["bpm"]!=126:
        return {"state":"NO_COMPARABLE_CLOCK"}
    band=seal["band"]
    r=[x for x in assess.reference(mid,band) if BANDS[band][0]<=x[0]<=BANDS[band][1]]
    rb, bad, _=expand.project(r,BANDS[band],126,seal["frames"]/seal["sample_rate"],1/seal["sample_rate"])
    pb=seal["bars"]
    for_ref=expand.signatures(rb,len(rb),0)
    emitted=expand.signatures(pb,len(pb),0)
    out={"state":"PARTIAL_TRUTH_MIX","stock_in_band":len(seal["stock"]),
         "grid": {"reference":sum(for_ref.values()), "matched":sum((for_ref & emitted).values()),
                  "offgrid_emissions":seal["stats"].get("offgrid",0)},
         "patterns":{}}
    for label,full in (("attack",False),("complete_command",True)):
        m=assess.compare_notes(r,seal["stock"],full)
        out[label]={k:m[k] for k in ("correct","omitted_commands","reference_commands")}
    for L in expand.v304.LENGTHS:
        c=Counter()
        for row in seal["candidates"]:
            if row["length"]==L:
                c[row["shape"].lower()]+=1
        for i in range(0,len(rb)-2*L+1,L):
            a=expand.signatures(rb,L,i)
            if set(range(i,i+2*L)) & bad or a != expand.signatures(rb,L,i+L) or sum(a.values())<2:
                continue
            c["target_reference_repetitions"]+=1
            if (not set(range(i,i+2*L)) & set(seal["bad_bars"])
                and a==expand.signatures(pb,L,i)==expand.signatures(pb,L,i+L)):
                c["full_grid_equality_diagnostic"]+=1
        out["patterns"][16*L]=dict(c)
    return out

def evaluate(folder,mid):
    folder=Path(folder)
    expected={(m,a,b) for m in MODELS for a in ("mix",*BANDS) for b in (BANDS if a=="mix" else (a,))}
    verified={}
    # Cargar todos los sellos antes de abrir referencias.
    for model,arm,band in sorted(expected):
        f=folder/f"seal-{model}-{arm}-{band}.json"
        s=read(f)
        if (s["model"],s["arm"],s["band"])!=(model,arm,band):
            raise ValueError("Sello mal vinculado")
        verified[model,arm,band]=(s,digest(f))
    out={"confidence":None,"selection":"BLOCKED_FOR_SELECTION", "clocks":read(folder/"clocks.json"),
         "midi_sha256":assess.MIDI_SHA, "reference_use":"SOLO_EVALUACION", "arms":{}}
    for (model,arm,band),(s,sha) in verified.items():
        if arm=="mix":
            result=coverage(s,mid)
        else:
            result=assess.evaluate(s,mid)
            result.pop("eligible_private_examples",None)
        out["arms"][f"{model}-{arm}-{band}"]={
          "seal_sha256":sha, "stock_sha256":s["target_emissions_sha256"],"census":s["census"], **result}
    return out

if __name__ == "__main__":
    cmd,*args=sys.argv[1:]
    if cmd=="seal":
        seal(*args)
    elif cmd=="evaluate":
        print(json.dumps(evaluate(*args), sort_keys=True, indent=2, allow_nan=False))
    else:
        raise SystemExit("seal CARPETA | evaluate CARPETA MIDI_CONGELADO")

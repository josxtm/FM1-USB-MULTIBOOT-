"""Offline laboratory capture. Inputs are pinned upstream source archives, never firmware installers."""
import argparse
from array import array
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import struct
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest

HOME = Path(__file__).resolve().parent
SOURCES = {
    "x0x": ("charlesvestal/fm1-x0x", "1.3.1", "37dbb026c7445a04f01b1c77e23fbdf8d362450e",
            "e58009f49c39b2dfd89d840a450357b0c4f8d90eb1d84d70c39fd9841f4054ec"),
    "obervave": ("zvenson/obervave","3.8","962f18481dc9d9f0bbea15225c7f9e023cea813c",
                 "c3968dfe0a5c7f9ed74c58c7ab95675acc77665daf6f95f07213173d62990481"),
    "sloopdx": ("zvenson/dxsloop","4.0.2","23304e509ace95bc5448ba431df7c515ef4c6282",
                "627218ee945736d70a5e103b7d32d5e632827a913f343fc3e7550672c9de6fc8"),
}
OBV = (
    ("resonante",6,"FAT BASS",(36,43),500,((74,44),(71,80))),
    ("subgrave",16,"SUB BASS",(31,36),500,()),
    ("pluck",20,"CLAV PLUCK",(55,60),180,()),
    ("lead",15,"SQUARE LD",(60,67),500,()),
    ("pad",8,"SWEEP PAD",(55,60),900,()),
)
CC_ARGS = ["-O2", "-w", "-ffp-contract=off"]
CC = os.environ.get("CC","cc")

def hashbytes(data):
    return hashlib.sha256(data).hexdigest()

def sha(path):
    return hashbytes(Path(path).read_bytes())

def run(argv,cwd=None):
    return subprocess.check_output([str(x) for x in argv],cwd=cwd,text=True)

def riff_float(raw):
    if len(raw)%4:
        raise ValueError("PCM float32 truncado")
    fmt=struct.pack("<HHIIHH",3,1,44100,176400,4,32)
    return b"RIFF"+struct.pack("<I",36+len(raw))+b"WAVEfmt "+struct.pack("<I",16)+fmt+b"data"+struct.pack("<I",len(raw))+raw

def measure(wav):
    b=Path(wav).read_bytes()
    if b[:4]!=b"RIFF" or b[8:12]!=b"WAVE" or struct.unpack_from("<I",b,4)[0]+8!=len(b):
        raise ValueError("RIFF o longitud invalidos")
    i=12
    chunks={}
    while i+8<=len(b):
        tag,n=struct.unpack_from("<4sI",b,i)
        p=i+8
        if p+n>len(b) or (tag in chunks and tag in (b"fmt ",b"data")):
            raise ValueError("Chunks WAV invalidos")
        chunks[tag]=b[p:p+n]
        i=p+n+(n%2)
    if i!=len(b) or not all(k in chunks for k in (b"fmt ",b"data")):
        raise ValueError("WAV incompleto")
    kind,ch,fs,_,ba,bits=struct.unpack_from("<HHIIHH",chunks[b"fmt "])
    data=chunks[b"data"]
    if fs!=44100 or ch not in (1,2) or ba!=ch*bits//8 or not data or len(data)%ba:
        raise ValueError("Geometria inesperada")
    if (kind,bits)==(3,32):
        x=array("f",data)
        fsd=1
    elif (kind,bits)==(1,16):
        x=array("h",data)
        fsd=32768
    else:
        raise ValueError("Codificacion no admitida")
    if sys.byteorder!="little":
        x.byteswap()
    peak=max(abs(y) for y in x)
    if not all(math.isfinite(y) for y in x) or not 1e-5<peak/fsd<32767/32768:
        raise ValueError("PCM no finito, inaudible por criterio o clipping")
    early=max(abs(y) for y in x[:fs*8//100*ch])/fsd
    if early>1e-6:
        raise ValueError("Senal inesperada antes del comando")
    return {"wav_sha256":sha(wav),"pcm_sha256":hashbytes(data),"frames":len(data)//ba,"rate_hz":fs,
            "channels":ch,"format":"FLOAT32LE" if kind==3 else "PCM16LE","pcm_bytes":len(data),
            "peak":round(peak/fsd,8),"rms":round(math.sqrt(sum((y/fsd)**2 for y in x)/len(x)),8),
            "pico_antes_de_80ms":round(early,8)}

def unpack(archives, root):
    paths={}
    for fw, (_,_,_,digest) in SOURCES.items():
        src=archives/(fw+".tgz")
        if sha(src)!=digest:
            raise ValueError("Archivo de fuente fuera de revision: "+fw)
        sub=root/fw
        sub.mkdir()
        with tarfile.open(src,"r:gz") as t:
            t.extractall(sub,filter="data")
        matches=[p for p in sub.iterdir() if p.is_dir()]
        if len(matches)!=1:
            raise ValueError("Archivo sin raiz unica: "+fw)
        paths[fw]=matches[0]
    return paths

def build(paths, root):
    out={id:root/(id+"-host") for id in SOURCES}
    cwd=paths["x0x"]
    (cwd/"build/gen").mkdir(parents=True,exist_ok=True)
    run([sys.executable,"tools/gen_drum_samples.py","build/gen/x0x_drum_samples.h"],cwd)
    run([CC,*CC_ARGS,"-std=c99","-Ifirmware/src/dsp","-Ifirmware/src","-Ibuild/gen","-o",out["x0x"],
         HOME/"capture_x0x.c","firmware/src/dsp/bass303.c","firmware/src/dsp/drum909.c","-lm"],cwd)
    cwd=paths["sloopdx"]
    (cwd/"build/gen").mkdir(parents=True,exist_ok=True)
    run([sys.executable,"tools/gen_tables.py","build/gen/felucca_tables.h"],cwd)
    run([CC,*CC_ARGS,"-Ibuild/gen","-Ifirmware/src","-Itests","-o",out["sloopdx"],
         HOME/"capture_dx.c","-lm","-pthread"],cwd)
    cwd=paths["obervave"]
    run([CC,*CC_ARGS,"-DOBV_HOST","-Ifirmware/src","-Ifirmware/gen","-o",out["obervave"],
         "firmware/src/obervave.c"],cwd)
    return out

def capture(out,root):
    rows=[]
    for category, mode, variants in (("acid_bass","acid",(36,43)),("bombo_909","kick",(65,100))):
        for v in variants:
            id=f"x0x_{category}_{v}"
            raw=root/(id+".f32")
            params=json.loads(run([out["x0x"],mode,v,raw]))
            path=root/(id+".wav")
            path.write_bytes(riff_float(raw.read_bytes()))
            raw.unlink()
            rows.append({"id":id,"firmware":"x0x","family":category,
                         "verification":"HOST_DSP_OFICIAL","engine":"bass303" if mode=="acid" else "drum909 DR_BD",
                         "midi_note":v if mode=="acid" else None,"velocity_midi":None,
                         "trigger_gain":v/100 if mode=="kick" else None,"command_start_frame":4410,
                         "command_gate_frames":22050 if mode=="acid" else None,
                         "settings":{"engine_readback":params,"accent":True if mode=="acid" else None,
                                     "slide":False if mode=="acid" else None,"lite":False if mode=="acid" else None,
                                     "mix":"dry_engine_only"},**measure(path)})
    for note in (36,43):
        id=f"sloopdx_fm_bass_{note}"
        path=root/(id+".wav")
        p=json.loads(run([out["sloopdx"],note,path]))
        rows.append({"id":id,"firmware":"sloopdx","family":"bajo_fm","verification":"HOST_DSP_OFICIAL",
                     "engine":"DX7/msfa, FM BASS de autor, algoritmo mostrado 5","midi_note":note,
                     "velocity_midi":p["velocity"],"command_start_frame":p["start_frame"],
                     "command_gate_frames":p["gate_frames"],
                     "settings":{"host_readback":p,"preset_definition":"tools/gen_dx7_bank.py / FM BASS"},
                     **measure(path)})
    for category, program, name, notes, gate, ccs in OBV:
        for note in notes:
            id=f"obervave_{category}_{note}"
            stem=root/id
            config=(f"2600 midi 0xc0 {program} 0\n"
                    +"".join(f"{2650+i*10} midi 0xb0 {c} {v}\n" for i,(c,v) in enumerate(ccs))
                    +f"2800 midi 0x90 {note} 96\n2900 voices\n{2800+gate} midi 0x80 {note} 0\n4900 end\n")
            score=stem.with_suffix(".script")
            score.write_bytes(config.encode("ascii"))
            log=run([out["obervave"],stem,score],root)
            witness=re.search(r"2900 ms\s+VOICES gated=([1-9]\d*)",log)
            if not witness:
                raise ValueError("OberVave no registro voz durante el gate")
            rows.append({"id":id,"firmware":"obervave","family":category,
                         "verification":"HOST_APLICACION_OFICIAL","engine":"OberVave VA",
                         "midi_note":note,"velocity_midi":96,"command_start_ms_host":2800,
                         "command_gate_ms_host":gate,
                         "settings":{"program_midi_index_zero_based":program,"factory_voice":name,
                                     "definition":"firmware/src/obv_patches.h / FACTORY",
                                     "control_changes":[list(x) for x in ccs],
                                     "mixer":"defaults del host, no declarado seco",
                                     "event_script_sha256":sha(score),"voices_gated_at_host_ms_2900":int(witness.group(1))},
                         **measure(stem.with_suffix(".wav"))})
    if len({x["pcm_sha256"] for x in rows})!=16:
        raise ValueError("Condiciones duplicadas o falta de realizaciones")
    return rows

class QA(unittest.TestCase):
    def probe(self,raw):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"p.wav"
            p.write_bytes(raw)
            return measure(p)

    def test_float_pcm_sha(self):
        raw=bytes(44100*4)+struct.pack("<f",.2)
        r=self.probe(riff_float(raw))
        self.assertEqual((r["frames"],r["pcm_sha256"]),(44101,hashbytes(raw)))

    def test_silence_clip_and_nonfinite(self):
        for value in (0.,1.,float("nan"),float("inf")):
            with self.subTest(value=value),self.assertRaises(ValueError):
                self.probe(riff_float(bytes(44100*4)+struct.pack("<f",value)))

    def test_invalid_riff_size(self):
        with self.assertRaises(ValueError):
            self.probe(riff_float(bytes(44100*4))[:-2])

    def test_before_command(self):
        with self.assertRaises(ValueError):
            self.probe(riff_float(struct.pack("<f",.2)+bytes(44100*4)))

    def test_conditions(self):
        self.assertEqual(len({name for name,*_ in OBV}),5)
        self.assertTrue(all(len(set(notes))==2 for _,_,_,notes,_,_ in OBV))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--archives",type=Path)
    parser.add_argument("--out",type=Path)
    parser.add_argument("--pruebas",action="store_true")
    args=parser.parse_args()
    if args.pruebas:
        sys.exit(not unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(QA)).wasSuccessful())
    if not args.archives or not args.out or sys.byteorder!="little":
        parser.error("Se requieren archivos fuente, salida nueva y host little-endian")
    t=time.perf_counter()
    target=args.out.resolve()
    target.mkdir()
    with tempfile.TemporaryDirectory(prefix="fm1-t05-") as d:
        root=Path(d)
        paths=unpack(args.archives.resolve(),root)
        out=build(paths,root)
        print(f"build_seconds={time.perf_counter()-t:.4f}",file=sys.stderr)
        t=time.perf_counter()
        first=capture(out,target)
        again=root/"replay"
        again.mkdir()
        second=capture(out,again)
        if first!=second:
            raise ValueError("Divergencia al recapturar")
        print(f"render_32_seconds={time.perf_counter()-t:.4f}",file=sys.stderr)
        per_source={}
        for fw,(repo,version,rev,archive) in SOURCES.items():
            watched={"x0x":["firmware/src/dsp/bass303.c","firmware/src/dsp/drum909.c",
                            "build/gen/x0x_drum_tables.h"],
                     "obervave":["firmware/src/obervave.c","firmware/src/obv_patches.h","tests/host.c"],
                     "sloopdx":["firmware/src/dx7_bank.h","tools/gen_dx7_bank.py","tests/hostsim.c",
                               "build/gen/felucca_tables.h"]}[fw]
            per_source[fw]={"repo":repo,"version":version,"revision":rev,"source_archive_sha256":archive,
                            "source_url":f"https://codeload.github.com/{repo}/tar.gz/{rev}",
                            "licencia_codigo":"GPL-3.0-only; retener LICENSING.md del autor",
                            "licensing_url":f"https://github.com/{repo}/blob/{rev}/LICENSING.md",
                            "host_sha256":sha(out[fw]),"sha_local_por_fuente":{s:sha(paths[fw]/s) for s in watched},
                            "acoustic_equivalence_physical":"NOT_TESTED",
                            "audio_distribution":"LOCAL_ONLY"}
        e={"schema":"FM1-SOUND-REFERENCE/0","id":"T05","confidence":None,
           "selection":"BLOCKED_FOR_SELECTION","split":"PILOT_DEVELOPMENT_ONLY",
           "refs":first,"replay_exact":len(first),"sources":per_source,
           "environment":{"os":platform.system(),"arch":platform.machine(),
                          "python":platform.python_version(),"cc":run([CC,"--version"]).splitlines()[0]},
           "code_sha256":{n:sha(HOME/n) for n in ("capture_t05.py","capture_x0x.c","capture_dx.c")}}
        (target/"T05-EVIDENCE.json").write_bytes((json.dumps(e,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode())
if __name__=="__main__":
    main()

"""Validated, bounded profile staging. Never writes the active session profile."""
import json
import os
import stat
import tempfile
from pathlib import Path
from midi_engine import load_profile

MAX_PROFILE=16384
MAX_ROUTES=32

def normalize_profile(data):
    if not isinstance(data,dict) or not isinstance(data.get("routes"),list):
        raise ValueError("perfil inválido")
    if len(data["routes"])>MAX_ROUTES:
        raise ValueError("máximo 32 rutas")
    if type(data.get("bpm")) not in (int,float) or not 40<=data["bpm"]<=240:
        raise ValueError("BPM debe ser 40–240")
    for row in data["routes"]:
        if not isinstance(row,dict):
            raise ValueError("ruta inválida")
        for key,limit in (("kinds",7),("cc_allow",120)):
            seq=row.get(key)
            if not isinstance(seq,list) or len(seq)>limit or any(type(v) is not int for v in seq):
                raise ValueError("lista MIDI inválida")
            if len(set(seq))!=len(seq):
                raise ValueError("lista MIDI duplicada")
    engine,clock=load_profile(data)
    result={"master":engine.master,"bpm":float(data["bpm"]),
            "routes":[dict(source=r.source,destination=r.destination,input_channel=r.input_channel,
                           output_channel=r.output_channel,kinds=list(r.kinds),cc_allow=list(r.cc_allow))
                      for r in engine.routes]}
    if "steppa" in data:
        result["steppa"]=engine.steppa
    if len(encode(result))>MAX_PROFILE:
        raise ValueError("perfil demasiado grande")
    return result

def profile_from_status(status):
    return {k:status[k] for k in ("master","bpm","routes","steppa") if k in status}

def encode(data):
    return json.dumps(data,ensure_ascii=True,allow_nan=False,indent=2).encode()+b"\n"

def private_parent(path):
    parent=Path(path).parent
    info=parent.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode&0o077:
        raise PermissionError("use a private directory owned by the current user")
    return parent

class DraftStore:
    """Single fixed staging path in a private directory; atomic replacement."""
    def __init__(self,directory):
        self.path=Path(directory)/"profile.pending.json"
        private_parent(self.path)
    def read(self):
        try:
            fd=os.open(self.path,os.O_RDONLY|os.O_NOFOLLOW)
        except FileNotFoundError:
            return None
        with os.fdopen(fd,"rb") as f:
            s=os.fstat(f.fileno())
            if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077:
                raise PermissionError("invalid draft permissions")
            raw=f.read(MAX_PROFILE+1)
        if len(raw)>MAX_PROFILE: raise ValueError("draft too large")
        return normalize_profile(json.loads(raw))
    def write(self,data):
        data=normalize_profile(data)
        parent=private_parent(self.path)
        fd,name=tempfile.mkstemp(prefix=".profile-",dir=parent)
        try:
            with os.fdopen(fd,"wb") as f:
                f.write(encode(data))
                f.flush()
                os.fsync(f.fileno())
            os.replace(name,self.path)
        finally:
            try: os.unlink(name)
            except FileNotFoundError: pass
        return data

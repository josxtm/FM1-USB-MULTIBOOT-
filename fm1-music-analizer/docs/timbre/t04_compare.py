"""Comparación diagnóstica, local y offline. No identifica instrumento ni preset."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import platform
import sys
import time
import unittest

import numpy as np
import scipy
from scipy.io.wavfile import read

from t02_observables import controls, describe, sha

HOME = Path(__file__).resolve().parent
MATRIX_SHA = "09a6d215e41024037acf051107895b384daa79ede317b4c1c68862582b2fadc4"
MANIFEST_SHA = "0be029bfe677e5a6e6813d01f3485238024023e6fd42b7c4d21af10fab1fbcff"
ANCHORS = {"grave_sostenido": "bajo", "grave_transitorio": "bombo_corto",
           "brillante_corto": "pluck", "brillante_sostenido": "pad"}
SCOPES = ("aislado_declarado", "mezcla", "desconocido")
PROHIBITED = {"version_en_conflicto", "snapshot", "tag_parcial"}


def load_matrix():
    path = HOME / "T03-MATRIZ.json"
    if sha(path) != MATRIX_SHA:
        raise ValueError("Matriz fuera de la revision congelada")
    m = json.loads(path.read_text(encoding="utf-8"))
    validate_matrix(m)
    return m


def validate_matrix(m):
    if (m["schema"] != "FM1-TIMBRE-CAPABILITIES/0" or m["confidence"] is not None
            or m["selection"] != "BLOCKED_FOR_SELECTION"):
        raise ValueError("Contrato no admitido")
    items = m["firmwares"]
    if len(items) != 15 or len({r["id"] for r in items}) != 15:
        raise ValueError("Cohorte no admitida")
    for item in items:
        refs = {s["id"]: s for s in item["fuentes"]}
        for rng in item["rangos_verificables"]:
            if rng["fuente"] not in refs or rng["min"] > rng["max"]:
                raise ValueError("Rango sin testigo o invertido")
        for r in item["rutas_t04"]:
            if (item["alcance"] in PROHIBITED or r["perfil"] not in ANCHORS
                    or r["fuente"] not in refs or not refs[r["fuente"]]["blob_git"]
                    or not refs[r["fuente"]]["revision"]
                    or not r["controles"] or len(set(r["controles"])) != len(r["controles"])):
                raise ValueError("Ruta de control no admisible")


def pcm(wav):
    fs, x = read(wav)
    if np.issubdtype(x.dtype, np.floating):
        return fs, x
    # scipy representa PCM24 alineado a izquierda en int32.
    if np.issubdtype(x.dtype, np.signedinteger):
        return fs, x.astype(np.float64) / (1 << (x.dtype.itemsize * 8 - 1))
    if x.dtype == np.uint8:
        return fs, (x.astype(np.float64) - 128) / 128
    raise ValueError("Tipo WAV no admitido")


def features(x, fs):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    step = round(.010 * fs)
    result = []
    for i, d in enumerate(describe(x, fs)):
        if d["estado"] != "DESCRITO":
            result.append(None)
            continue
        chunk = x[i*fs:(i+1)*fs]
        frames = chunk[:fs // step * step].reshape(-1, step, x.shape[1])
        rms = np.sqrt((frames**2).mean(axis=(1, 2)))
        result.append((sum(d["bandas"][:2]), float(np.clip(np.log2(d["centroide_hz"]/40)/6, 0, 1)),
                       d["persistencia_grave"], float((rms >= .1 * rms.max()).mean())))
    return result


def distance(a, b):
    ds = [abs(x-y) for x, y in zip(a, b, strict=True) if x is not None and y is not None]
    return float(sum(ds)/len(ds))


def profiles():
    fs, x = controls()
    return {p: features(x[label], fs)[0] for p, label in ANCHORS.items()}


def acoustic(v, anchors):
    if v is None:
        return {"rasgos": None, "distancias": {}, "perfil": None, "motivo": "ABSTAIN_LEVEL_OR_SPECTRUM"}
    scores = sorted((distance(v,a), p) for p, a in anchors.items())
    best, second = scores[:2]
    allowed = best[0] <= .16 and second[0]-best[0] >= .09
    return {"rasgos": dict(zip(("fraccion_grave","centroide_log_escalado","persistencia_grave",
                                 "ocupacion_rms"), v)),
            "distancias": {p:d for d,p in scores}, "perfil": best[1] if allowed else None,
            "motivo": "PERFIL_DIAGNOSTICO" if allowed else "ABSTAIN_DISTANCIA_O_AMBIGUEDAD"}


def documented(m, desc, scope):
    if scope not in SCOPES:
        raise ValueError("Alcance no admitido")
    out = {**desc, "alcance_declarado": scope, "hipotesis_instrumental": None,
           "preset": None, "confidence": None, "selection": "BLOCKED_FOR_SELECTION",
           "alternativas_manuales": []}
    if not desc["perfil"] or scope != "aislado_declarado":
        out["motivo_alternativas"] = "ABSTAIN_SIN_PERFIL_O_SIN_AISLAMIENTO_DECLARADO"
        return out
    paths = []
    for item in sorted(m["firmwares"], key=lambda item:item["id"]):
        for r in item["rutas_t04"]:
            if r["perfil"] == desc["perfil"]:
                source = next(s for s in item["fuentes"] if s["id"] == r["fuente"])
                paths.append({k:r[k] for k in ("motor","pagina","controles","razon")}
                             | {"firmware":item["id"], "version":item["version"],
                                "fuente":source["url"], "valores_inferidos":None})
    out["alternativas_manuales"] = paths[:3]
    out["motivo_alternativas"] = "RUTAS_DOCUMENTALES_NO_VALIDADAS" if paths else "ABSTAIN_SIN_TESTIGO"
    return out


def synth_eval():
    fs = 16000
    t = np.arange(fs)/fs
    cases = []
    for k, f in enumerate((49,58,62,70)):
        env = np.minimum(t/.04,1)*np.clip((.77+.025*k-t)/.03,0,1)
        x = .19 * env * (np.sin(2*np.pi*f*t)+.21*np.sin(2*np.pi*3*f*t))
        cases.append(("grave_sostenido",x))
    for k, tau in enumerate((.032,.039,.046,.053)):
        ph = (45+k*3)*t+85*.012*(1-np.exp(-t/.012))
        x = .17*np.exp(-t/tau)*np.cos(2*np.pi*ph)
        x[t >= .19] = 0
        cases.append(("grave_transitorio",x))
    for k, f in enumerate((250,312,382,451)):
        env = np.minimum(t/.004,1)*np.exp(-t/(.047+.008*k))
        cases.append(("brillante_corto", .18*env*(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2*f*t))))
    for k, f in enumerate((183,211,249,281)):
        env = np.minimum(t/(.24+.025*k),1)*np.clip((.94-t)/.06,0,1)
        cases.append(("brillante_sostenido", .14*env*sum(np.sin(2*np.pi*f*r*t) for r in (1,1.25,1.5))))
    return fs, [(label,np.asarray(x,dtype="<f4")) for label,x in cases]


def add(count, label, q):
    v=q["perfil"]
    count[label]["ventanas"]+=1
    count[label]["abstenciones" if v is None else "aciertos" if v==label else "errores"]+=1
    count[label]["con_rutas"]+=bool(q["alternativas_manuales"])


def evaluate(m, manifest=None):
    anchor=profiles()
    fs, cases=synth_eval()
    count={p:dict(ventanas=0,aciertos=0,errores=0,abstenciones=0,con_rutas=0) for p in ANCHORS}
    for ref, x in cases:
        add(count, ref, documented(m,acoustic(features(x,fs)[0],anchor),"aislado_declarado"))
    _,raw=controls()
    negatives={}
    for name in ("silencio","bajo_mas_bombo","percusion_tonal_cola","alias_am","alias_aditivo"):
        scope="mezcla" if name=="bajo_mas_bombo" else "desconocido"
        q=documented(m,acoustic(features(raw[name],fs)[0],anchor),scope)
        negatives[name]={"perfil":q["perfil"],"motivo":q["motivo"],"rutas":len(q["alternativas_manuales"]),
                         "hipotesis_instrumental":q["hipotesis_instrumental"]}
    h=None
    if manifest:
        if sha(manifest)!=MANIFEST_SHA:
            raise ValueError("Manifiesto historico fuera de la referencia congelada")
        p = json.loads(manifest.read_text())
        sets = {}
        for case in p["rows"]:
            for name, info in case["conditions"].items():
                wav = manifest.parent/info["wav"]
                if sha(wav)!=info["sha"]:
                    raise ValueError("WAV alterado")
                rate, x=pcm(wav)
                acts=[acoustic(v,anchor) for v in features(x,rate)]
                # El nombre de condición no entra en acoustic ni en features.
                sets.setdefault(name,[]).extend(acts)
        h={}
        for name, acts in sets.items():
            ref={"bass":"grave_sostenido","kick":"grave_transitorio"}.get(name)
            scope="aislado_declarado" if ref else "mezcla"
            obs=[documented(m,q,scope) for q in acts]
            h[name]={"ventanas":len(obs),"perfiles":dict(Counter(q["perfil"] or "ABSTAIN" for q in obs)),
                     "expectativa_descriptiva":ref,"aciertos":sum(q["perfil"]==ref for q in obs) if ref else None,
                     "errores":sum(q["perfil"] not in (ref,None) for q in obs) if ref else None,
                     "abstenciones":sum(q["perfil"] is None for q in obs),
                     "con_rutas":sum(bool(q["alternativas_manuales"]) for q in obs)}
    return {"id":"T04","estado":"DIAGNOSTICO_NO_VALIDADO","confidence":None,
            "selection":"BLOCKED_FOR_SELECTION","matriz_sha256":MATRIX_SHA,
            "codigo_sha256":sha(__file__),"t02_codigo_sha256":sha(HOME/"t02_observables.py"),
            "historico_manifiesto_sha256":MANIFEST_SHA if manifest else None,
            "entorno":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__,
                       "os":platform.system(),"arquitectura":platform.machine()},
            "controles_pcm_sha256":hashlib.sha256(b"".join(x.tobytes() for _,x in cases)).hexdigest(),
            "control_retenido":count,"negativos":negatives,"historico":h}


class QA(unittest.TestCase):
    def setUp(self):
        self.m=load_matrix()
        self.a=profiles()
        self.fs,self.x=controls()

    def q(self,x,scope):
        return documented(self.m,acoustic(features(x,self.fs)[0],self.a),scope)

    def test_silence(self):
        self.assertIsNone(self.q(self.x["silencio"],"aislado_declarado")["perfil"])

    def test_mixture_and_unknown_never_route(self):
        for scope in ("mezcla","desconocido"):
            self.assertEqual(self.q(self.x["bajo"],scope)["alternativas_manuales"],[])

    def test_multiroute_without_values(self):
        q=self.q(self.x["bajo"],"aislado_declarado")
        self.assertGreaterEqual(len(q["alternativas_manuales"]),2)
        self.assertTrue(all(r["valores_inferidos"] is None for r in q["alternativas_manuales"]))
        self.assertIsNone(q["hipotesis_instrumental"])
        self.assertIsNone(q["preset"])

    def test_pcm_alias(self):
        self.assertEqual(self.q(self.x["alias_am"],"desconocido"),self.q(self.x["alias_aditivo"],"desconocido"))

    def test_weak_margin(self):
        common=self.a["grave_sostenido"]
        self.assertIsNone(acoustic(common,{"a":common,"b":common})["perfil"])

    def test_range_and_sources(self):
        validate_matrix(self.m)
        bad=self.m["firmwares"][0]
        bad["rangos_verificables"]=[dict(fuente="no_existente",min=0,max=1)]
        with self.assertRaises(ValueError):
            validate_matrix(self.m)

    def test_gain_antiphase(self):
        x=self.x["bajo"]
        np.testing.assert_allclose(features(x,self.fs),features(x*.5,self.fs),rtol=0,atol=1e-7)
        np.testing.assert_allclose(features(x,self.fs),features(np.column_stack((x,-x)),self.fs))

    def test_rejects_provisional_candidate(self):
        a,b=self.m["firmwares"][:2]
        a["alcance"]="snapshot"
        a["rutas_t04"]=b["rutas_t04"]
        with self.assertRaises(ValueError):
            validate_matrix(self.m)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--historico",type=Path)
    parser.add_argument("--wav",type=Path)
    parser.add_argument("--alcance",choices=SCOPES,default="desconocido")
    parser.add_argument("--pruebas",action="store_true")
    args=parser.parse_args()
    if args.pruebas:
        sys.exit(not unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(QA)).wasSuccessful())
    t=time.perf_counter()
    m=load_matrix()
    if args.wav:
        fs,x=pcm(args.wav)
        a=profiles()
        result=[documented(m,acoustic(v,a),args.alcance) for v in features(x,fs)]
    else:
        result=evaluate(m,args.historico)
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2))
    print("seconds=%.6f"%(time.perf_counter()-t),file=sys.stderr)


if __name__=="__main__":
    main()

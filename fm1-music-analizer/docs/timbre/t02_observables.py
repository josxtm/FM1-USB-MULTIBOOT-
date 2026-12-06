"""Diagnóstico T02. No realiza transcripción, separación ni clasificación."""
import argparse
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


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def describe(x, fs):
    if fs < 8000:
        raise ValueError("Frecuencia inferior a 8 kHz, fuera del protocolo")
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    if x.ndim != 2 or x.shape[1] not in (1, 2) or not np.isfinite(x).all():
        raise ValueError("Se requiere PCM finito, mono o estéreo")
    n, hop = 2048, 512
    bin_hz = np.fft.rfftfreq(n, 1 / fs)
    band_edges = (20, 80, 160, 320, 2000, np.inf)
    bands = [(bin_hz >= a) & (bin_hz < b) for a, b in zip(band_edges, band_edges[1:])]
    valid = bin_hz >= 20
    weights = np.full(len(bin_hz), 2.)
    weights[[0, -1]] = 1.
    win = np.hanning(n)
    rows = []
    step = round(.010 * fs)
    for i in range(len(x) // fs):
        clip = x[i * fs:(i + 1) * fs]
        trunc = len(clip) // step * step
        rms = np.sqrt((clip[:trunc].reshape(-1, step, x.shape[1]) ** 2).mean(axis=(1, 2)))
        if rms.max() < 10 ** (-70 / 20):
            rows.append({"estado": "ABSTAIN_LEVEL"})
            continue
        ix = np.arange(0, fs - n + 1, hop)[:, None] + np.arange(n)
        spec = np.fft.rfft(clip[ix] * win[None, :, None], axis=1)
        p = (np.abs(spec) ** 2).mean(axis=2) * weights
        total = p[:, valid].sum(axis=1)
        # Aunque haya energía temporal, un bloque sin soporte espectral es no evaluable.
        if not total.max() > 0:
            rows.append({"estado": "ABSTAIN_SPECTRUM"})
            continue
        active = total >= 1e-4 * total.max()
        active_spec = p[active].sum(axis=0)
        denom = active_spec[valid].sum()
        frac = [float(active_spec[m].sum() / denom) for m in bands]
        low = p[:, bands[0] | bands[1]].sum(axis=1)
        persistence = None if sum(frac[:2]) < .05 or low.max() <= 0 else float(
            (low >= .1 * low.max()).mean())
        db = 20 * np.log10(np.maximum(rms, 1e-6))
        rows.append({
            "estado": "DESCRITO",
            "bandas": frac,
            "centroide_hz": float(np.dot(active_spec[valid], bin_hz[valid]) / denom),
            "persistencia_grave": persistence,
            "rms_rango_db": float(np.percentile(db, 90) - np.percentile(db, 10)),
            "rms_pico_dbfs": float(20 * np.log10(rms.max())),
        })
    return rows


def controls():
    fs = 16000
    t = np.arange(fs) / fs
    # Señales de autoría propia; las etiquetas indican cómo se construyeron.
    def gate(end, attack):
        return np.minimum(t / attack, 1) * np.clip((end - t) / .025, 0, 1)

    bass = .20 * gate(.78, .025) * (np.sin(2*np.pi*55*t) + .28*np.sin(2*np.pi*110*t))
    kick = .21 * np.exp(-t / .042) * np.sin(2*np.pi*(44*t+105*.014*(1-np.exp(-t/.014))))
    kick[t >= .16] = 0
    drum_tail = .23 * np.exp(-t / .45) * np.sin(2*np.pi*55*t) * gate(.97, .010)
    pluck = .26 * np.exp(-t / .055) * (np.sin(2*np.pi*330*t) + .5*np.sin(2*np.pi*990*t))
    pad = .14 * gate(.92, .32) * sum(np.sin(2*np.pi*f*t) for f in (220, 277, 330))
    # AM tiene la expansión exacta cos(wc) + .25 cos(wc+wm) + .25 cos(wc-wm).
    # Las dos interpretaciones de prueba comparten deliberadamente la realización.
    alias = (.18 * (1 + .5*np.cos(2*np.pi*10*t)) * np.cos(2*np.pi*110*t)).astype('<f4')
    return fs, {k: np.asarray(v, dtype='<f4') for k, v in {
        "bajo": bass, "bombo_corto": kick, "percusion_tonal_cola": drum_tail,
        "pluck": pluck, "pad": pad, "bajo_mas_bombo": bass+kick,
        "bajo_mitad_ganancia": bass * .5, "silencio": t*0,
        "alias_am": alias, "alias_aditivo": alias.copy(),
    }.items()}


def aggregate(rows):
    observed = [r for r in rows if r["estado"] == "DESCRITO"]
    persist = [r["persistencia_grave"] for r in observed if r["persistencia_grave"] is not None]
    def med(k):
        return float(np.median([r[k] for r in observed])) if observed else None
    return {
        "ventanas": len(rows), "descritas": len(observed), "persistencia_medible": len(persist),
        "grave_mediana": float(np.median([sum(r["bandas"][:2]) for r in observed])) if observed else None,
        "centroide_mediano_hz": med("centroide_hz"),
        "persistencia_grave_mediana": float(np.median(persist)) if persist else None,
        "rms_rango_mediano_db": med("rms_rango_db"),
    }


def historic(manifest):
    scope = ["bass", "kick", "coincident_file_starts", "kick_late_120ms"]
    if sha(manifest) != "0be029bfe677e5a6e6813d01f3485238024023e6fd42b7c4d21af10fab1fbcff":
        raise ValueError("Manifiesto histórico fuera de revisión")
    plan = json.loads(manifest.read_text())
    assert len(plan["rows"]) == 2 and all(set(r["conditions"]) == set(scope) for r in plan["rows"])
    rows = []
    for r in plan["rows"]:
        for condition, source in r["conditions"].items():
            wav = manifest.parent / source["wav"]
            digest = sha(wav)
            if digest != source["sha"]:
                raise ValueError("WAV histórico no coincide con su SHA congelado")
            fs, x = read(wav)
            if len(x) != r["frames"] or fs != 44100 or x.ndim != 1 or x.dtype != np.float32:
                raise ValueError("Geometría inesperada del WAV histórico")
            rows.append((condition, digest, len(x), describe(x, fs)))
            if sha(wav) != digest:
                raise ValueError("WAV alterado durante el ensayo")
    return {
        "sha_manifiesto_corte62": sha(manifest), "wav_congelados_verificados": len(rows),
        "sha_wav_por_condicion": {k: [r[1] for r in rows if r[0] == k] for k in scope},
        "tramas_wav": [r[2] for r in rows[::len(scope)]],
        "agregados": {k: aggregate([v for r in rows if r[0] == k for v in r[3]]) for k in scope},
    }


class QA(unittest.TestCase):
    def setUp(self):
        self.fs, self.x = controls()

    def desc(self, key):
        return describe(self.x[key], self.fs)[0]

    def test_silencio_y_nivel(self):
        self.assertEqual(self.desc("silencio"), {"estado": "ABSTAIN_LEVEL"})
        self.assertEqual(describe(self.x["bajo"] * 1e-5, self.fs)[0]["estado"], "ABSTAIN_LEVEL")

    def test_escala(self):
        a, b = self.desc("bajo"), self.desc("bajo_mitad_ganancia")
        np.testing.assert_allclose(a["bandas"], b["bandas"], rtol=0, atol=1e-7)
        for k in ("persistencia_grave", "centroide_hz"):
            self.assertAlmostEqual(a[k], b[k], places=7)
        self.assertAlmostEqual(a["rms_pico_dbfs"] - b["rms_pico_dbfs"], 20*np.log10(2), places=7)

    def test_rango_con_suelo_absoluto_no_es_invariante(self):
        a, b = self.desc("bajo"), self.desc("bajo_mitad_ganancia")
        self.assertAlmostEqual(a["rms_rango_db"] - b["rms_rango_db"], 20*np.log10(2), places=7)

    def test_identico_e_indeterminable(self):
        self.assertEqual(self.x["alias_am"].tobytes(), self.x["alias_aditivo"].tobytes())
        self.assertEqual(self.desc("alias_am"), self.desc("alias_aditivo"))
        t = np.arange(self.fs) / self.fs
        add = .18 * (np.cos(2*np.pi*110*t)
                    + .25*np.cos(2*np.pi*120*t) + .25*np.cos(2*np.pi*100*t))
        np.testing.assert_allclose(add, self.x["alias_am"], rtol=0, atol=2e-8)

    def test_persistencia_distingue_bombo_corto_no_toda_percusion(self):
        self.assertGreater(self.desc("bajo")["persistencia_grave"],
                           self.desc("bombo_corto")["persistencia_grave"])

    def test_estereo_opuesto_no_cancela(self):
        x = self.x["bajo"]
        self.assertEqual(describe(x, self.fs), describe(np.column_stack((x, -x)), self.fs))

    def test_cobertura_y_rechazo(self):
        self.assertEqual(len(describe(np.tile(self.x["pad"], 3)[:-1], self.fs)), 2)
        with self.assertRaises(ValueError):
            describe(np.ones(self.fs) * np.nan, self.fs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--historico", type=Path)
    parser.add_argument("--pruebas", action="store_true")
    args = parser.parse_args()
    if args.pruebas:
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(QA))
        sys.exit(not result.wasSuccessful())
    start = time.perf_counter()
    fs, signals = controls()
    evidence = {
        "id": "T02", "estado": "DIAGNOSTICO_SIN_SELECTOR", "confidence": None,
        "selection": "BLOCKED_FOR_SELECTION",
        "entorno": {"os": platform.system(), "arquitectura": platform.machine(),
                    "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "sintetico": {k: {"sha_pcm_f32le": hashlib.sha256(x.tobytes()).hexdigest(),
                         **describe(x, fs)[0]} for k, x in signals.items()},
        "sintetico_fs": fs, "sintetico_muestras_por_control": fs,
        "historico": historic(args.historico) if args.historico else None,
        "fuente_sha256": sha(__file__),
    }
    print(json.dumps(evidence, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True))
    print("seconds=%.6f" % (time.perf_counter() - start), file=sys.stderr)


if __name__ == "__main__":
    main()

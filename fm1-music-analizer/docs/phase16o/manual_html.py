"""Actualiza la presentación del HTML privado de 305, sin editar su JSON."""
from pathlib import Path
import json
import re
import sys
from capture import digest

ORIGINAL = "de0bb0eee975bc10e0541e80d90b6985a5faa55860c53864be2481cbba08ef55"
NAMES = ("Do","Do♯","Re","Re♯","Mi","Fa","Fa♯","Sol","Sol♯","La","La♯","Si")

def name(p):
    if type(p) is not int or not 0 <= p <= 127:
        raise ValueError("Altura MIDI inválida")
    return f"{NAMES[p%12]}{p//12-1}"

def convert(path):
    if digest(path)!=ORIGINAL:
        raise ValueError("No corresponde al HTML privado verificado de 305")
    source=Path(path).read_text()
    pattern=r"<script[^>]*>(.*?)</script>"
    j=json.loads(re.search(pattern, source, re.S)[1])
    steps=j["steps"]
    if len(steps)!=16 or sum(bool(s["notes"]) for s in steps)!=8 or j["tempo_bpm"]!=140:
        raise ValueError("Geometría inesperada")
    def patch(m):
        s=int(m[1])
        pitches=[n["pitch_midi"] for n in steps[s-1]["notes"]]
        old=[] if m[2]=="Vacío" else [int(m[2])]
        if old!=pitches or steps[s-1]["step_one_based"]!=s:
            raise ValueError("Casilla no coincide con JSON")
        vals=[f"MIDI {p} · {name(p)}" for p in pitches]
        return f"Paso {s}</small><b>"+(" / ".join(vals) or "Vacío")+"</b>"
    html,n=re.subn(r"Paso (\d+)</small><b>([^<]+)</b>", patch, source)
    html=html.replace("16M · Uso privado","16O · Uso privado").replace(
        "Los números de la rejilla son alturas MIDI, no octavas de pantalla: comprueba la convención del firmware.",
        "Cada casilla activa muestra el número MIDI y el nombre de la nota (convención Do4 = MIDI 60). Si el firmware muestra otra octava, guíate por el número MIDI.").replace(
        "Elige un sonido, una duración y una velocidad de práctica a tu gusto. Esos valores no provienen de la grabación.",
        "Elige la duración, la velocidad y el sonido para el ejercicio. Duración, velocidad, instrumento y preset originales son desconocidos.")
    if n!=16 or j!=json.loads(re.search(pattern,html,re.S)[1]) or re.search(r"(?:src|href)\s*=",html):
        raise ValueError("Falló la verificación de autonomía o paridad")
    return html

if __name__=="__main__":
    path,out=sys.argv[1:]
    result=convert(path)
    with Path(out).open("x") as f:
        f.write(result)

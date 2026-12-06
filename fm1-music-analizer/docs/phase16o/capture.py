"""First Light: captura Dettato GROUPED sin observadores ni referencias."""
from pathlib import Path
import hashlib
import json
import sys
import wave

ARMS = {
    "mix": ("c49fae35ce6dfdb80deccbed353e0c3603e1344229efb9ecc190cb183bd585a2",
            "4bd2bea475c031044225f958ff4170a257fc6c7735bd84d80930b0b639c80f2e"),
    "grave": ("bfd645f3a1168b32e53b728c2adeda42a6a5353af8534cc7fc491d79b5d571d0",
              "56b0a676ba90506bc872862b74a853b8c0a0cb2d41c7fbf35ab0b34ca721a470"),
    "melodico": ("7c6b88ba0197527d8c29e4c9d27f26414cd125833b9b49511b67d051d7d7a0c7",
                 "8045863697bd6f68babbfedabe417008931fa24050d484dbdd3c818bda088e44"),
}

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify(wav, arm):
    expected_wav, expected_pcm = ARMS[arm]
    if digest(wav) != expected_wav:
        raise ValueError("WAV distinto de la realización congelada")
    with wave.open(str(wav), "rb") as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()) != (44100, 2, 2, 1344000):
            raise ValueError("Geometría de audio distinta")
        if hashlib.sha256(w.readframes(w.getnframes())).hexdigest() != expected_pcm:
            raise ValueError("PCM distinto de la realización congelada")
    return expected_wav

def serialize(result, sha):
    tracks = {"grouped": [], "drums_route": []}
    for t in result.tracks:
        route = "drums_route" if t.is_drum else "grouped"
        tracks[route].extend({"pitch": int(p), "onset": float(a), "end": float(b)}
              for a,b,p,*_ in t.notes)
    return {"wav_sha256": sha, "dettato": "2.0.1", "stage": "GROUPED", **tracks}

def main(wav, arm):
    sha = verify(wav, arm)
    import torch
    import dettato
    if dettato.__version__ != "2.0.1" or torch.__version__ != "2.7.1+cpu":
        raise ValueError("Versiones distintas a las fijadas")
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    def guard(event, args):
        if event == "socket.connect":
            raise RuntimeError("No se permiten conexiones durante la inferencia")
    sys.addaudithook(guard)
    return serialize(dettato.Dettato.from_pretrained("cpu").transcribe(wav), sha)

if __name__ == "__main__":
    print(json.dumps(main(*sys.argv[1:]), sort_keys=True, allow_nan=False))

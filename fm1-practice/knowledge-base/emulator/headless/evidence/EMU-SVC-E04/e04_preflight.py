"""E04: verifica entradas ya recuperadas. No descarga, instala ni ejecuta firmware."""
import argparse
import gzip
import hashlib
import io
import json
import re
import stat
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

PIN = "ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee"
FWI = "4db2dae6759d62a360117ac09f2c60350c49d080"
LIMIT = 64 * 1024 * 1024
ORIGINALS = {
    "fm1-emu-0.6.0-linux-x86_64.tar.gz": (3039602, "68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0"),
    "felucca-1.8.4.fwsc": (610286, "fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe"),
    "FM1-EMULATOR-LAB-EMU-DJ-001-r1.zip": (20146, "73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1"),
    "EMU-CJ-002-v0.6.0-linux-x86_64.zip": (1998883, "6263d08253cf3b8c8c1817a54c3b9894a9d253a5a43ceaac8ae96519b47f5ea3"),
    "EMU-CJ-003-native-headless-v0.6.0-linux-x86_64.zip": (2086572, "2964e0202e17e3d73fb15c6d0357c49eb6e17811c3cd815aeeb6692cbea0699a"),
    "FM1-EMULATOR-LAB-EMU-DJAV-003-r1.zip": (22003, "be8037a041b929d68bcbe3f730c4fce834f815b93b9a128aa9add91938a22b82"),
}
NATIVE = {
    "fm1-live": "dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6",
    "fm1-emu": "ea81fe9c400f5e093d628d9f59f199a52e78b629ea31933238a0b97541822ce0",
    "fm1-live-pcm24": "2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def rel(name):
    parts = name.split("/")
    need(not any(p in {"", ".", ".."} for p in parts) and not any(c in name for c in "\\:\x00"), "ruta no admisible")
    return PurePosixPath(name)


def read(root, name, size=None):
    path = root
    for part in rel(name).parts:
        path = path / part
        need(not path.is_symlink(), "enlace no admisible")
    need(path.is_file(), "falta archivo regular: " + name)
    with path.open("rb") as f:
        raw = f.read((LIMIT if size is None else size) + 1)
    need(len(raw) <= LIMIT if size is None else len(raw) == size, "tamaño no admisible: " + name)
    return raw


def verify_manifest(raw, read_member):
    verified = {}
    for line in raw.decode("utf-8").splitlines():
        m = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        need(m is not None, "formato de sumas inválido")
        digest, name = m.groups()
        rel(name)
        need(name not in verified and sha(read_member(name)) == digest, "hash/entrada inválida: " + name)
        verified[name] = digest
    need(bool(verified), "manifiesto vacío")
    return verified


def verify_zip(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files = [v for v in z.infolist() if not v.is_dir()]
        names = [v.filename for v in files]
        need(len(names) == len(set(names)) and sum(v.file_size for v in files) <= LIMIT, "ZIP no admisible")
        for v in files:
            rel(v.filename)
            need(not stat.S_ISLNK(v.external_attr >> 16), "enlace en ZIP")
        need(z.testzip() is None, "CRC ZIP incorrecto")
        sums = [n for n in names if PurePosixPath(n).name == "SHA256SUMS"]
        if sums == ["SHA256SUMS"]:
            verified = verify_manifest(z.read(sums[0]), z.read)
            manifest_name = sums[0]
        else:
            need(not sums and "MANIFEST.json" in names, "manifiesto ZIP ausente o ambiguo")
            manifest_name = "MANIFEST.json"
            verified = json.loads(z.read(manifest_name))
            for n, record in verified.items():
                rel(n)
                data = z.read(n)
                need(len(data) == record["bytes"] and sha(data) == record["sha256"], "miembro ZIP incorrecto: " + n)
        need(set(verified) | {manifest_name} == set(names) and manifest_name not in verified, "ZIP no cubierto por manifiesto")
        for n in names:
            if PurePosixPath(n).name == "fm1-live-pcm24":
                need(sha(z.read(n)) == NATIVE["fm1-live-pcm24"], "PCM24 inesperado")
        return {"crc": "PASS", "members": len(names), "manifest_files": len(verified)}


def verify_original(primary, replica, name, pin):
    size, digest = pin
    a, b = read(primary, name, size), read(replica, name, size)
    need(sha(a) == digest and a == b, "identidad o réplica incorrecta: " + name)
    out = {"bytes": size, "sha256": digest, "byte_equal": True, "crc": "NOT_APPLICABLE"}
    if name.endswith(".zip"):
        out.update(verify_zip(a))
    elif name.endswith(".tar.gz"):
        with gzip.GzipFile(fileobj=io.BytesIO(a)) as stream:
            unzipped = stream.read(LIMIT+1)  # Lee hasta EOF; gzip valida CRC y tamaño.
        need(len(unzipped) <= LIMIT, "TAR excede límite")
        with tarfile.open(fileobj=io.BytesIO(unzipped), mode="r:") as t:
            members = t.getmembers()
            for exe in ("fm1-live", "fm1-emu"):
                matches = [m for m in members if m.isfile() and PurePosixPath(m.name).name == exe]
                need(len(matches) == 1, "miembro TAR ausente o ambiguo")
                with t.extractfile(matches[0]) as f:
                    need(sha(f.read()) == NATIVE[exe], "binario TAR inesperado")
        out.update(crc="PASS", members=len(members))
    return out


def verify_tree(root, expected_manifest_sha, expected_count):
    raw = read(root, "SHA256SUMS")
    need(sha(raw) == expected_manifest_sha, "manifiesto externo no fijado")
    values = verify_manifest(raw, lambda n: read(root, n))
    need(len(values) == expected_count, "inventario inesperado")
    return values


def verify_fwi(root):
    summary = json.loads(read(root, "summary.json"))
    need(set(summary["cases"]) == {"pilot", "no-panel", "idle"}, "cohorte FWI inesperada")
    for case, entry in summary["cases"].items():
        req = json.loads(read(root, case+"-request.json"))
        raw = read(root, case+"-receipt.json")
        receipt = json.loads(raw)
        canonical = json.dumps(req, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        need(entry["request_sha256"] == receipt["request_sha256"] == sha(canonical), "solicitud FWI no vinculada")
        need(entry["receipt_sha256"] == sha(raw), "recibo FWI no vinculado")
        need(all(req[k] == receipt[k] for k in ("schema","profile","mode","engine_sha256","subject_sha256")), "identidad FWI")
        need(receipt["status"] == "CAPTURE_VERIFIED" and entry["exit_dispatch"] == entry["exit_verify_only"] == 0, "estado FWI")
        need(set(receipt["capabilities"]) == set(req["capabilities"]) and all(
            item["status"] == "CAPTURE_VERIFIED" for item in receipt["capabilities"].values()), "capacidades FWI")
    return {"documentary_cases": 3, "raw_capture_readback": "NOT_EXECUTED", "consumer_acceptance": "NOT_VERIFIED"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("primary", "replica", "candidate", "fwi"):
        p.add_argument(name, type=Path)
    p.add_argument("--candidate-manifest-sha", required=True)
    p.add_argument("--fwi-manifest-sha", required=True)
    a = p.parse_args()
    try:
        need(a.primary.resolve() != a.replica.resolve(), "réplica debe tener raíz independiente")
        o = {n: verify_original(a.primary, a.replica, n, v) for n, v in ORIGINALS.items()}
        c = verify_tree(a.candidate, a.candidate_manifest_sha, 16)
        f = verify_tree(a.fwi, a.fwi_manifest_sha, 9)
        result = {"status":"PASS_CUSTODY_READBACK", "originals":o,
                  "candidate":{"commit":PIN,"verified_files":len(c)},
                  "fwi":{"commit":FWI,"verified_files":len(f),**verify_fwi(a.fwi)},
                  "deployment":"NOT_EXECUTED"}
    except (OSError, ValueError, KeyError, TypeError, EOFError, zipfile.BadZipFile, tarfile.TarError) as e:
        p.exit(2, f"BLOCKED_CUSTODY: {e}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

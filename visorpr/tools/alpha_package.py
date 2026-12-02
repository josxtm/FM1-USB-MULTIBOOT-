"""Prepare the VisorPR Alpha signing input or sign it on its owner's machine."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

APP_ID = "com.josxtm.visorpr"
VERSION = "0.2.0-alpha"
CODE = 3
STEM = f"VisorPR-v{VERSION}"
UNSIGNED = STEM + "-unsigned.apk"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sdk_tool(name):
    sdk = os.getenv("ANDROID_HOME") or os.getenv("ANDROID_SDK_ROOT")
    if sdk:
        path = Path(sdk) / "build-tools" / "35.0.0" / name
        if path.is_file():
            return str(path)
    path = shutil.which(name)
    if path:
        return path
    raise SystemExit(f"Instala Android SDK Build Tools 35.0.0 o añade {name} al PATH.")


def inspect_apk(path):
    output = subprocess.check_output([sdk_tool("aapt"), "dump", "badging", str(path)], text=True)
    package = next(line for line in output.splitlines() if line.startswith("package:"))
    fields = dict(re.findall(r"(\w+)='([^']*)'", package))
    if (fields["name"], fields["versionName"], fields["versionCode"]) != (APP_ID, VERSION, str(CODE)):
        raise ValueError("Identidad o versión inesperada del APK")
    if "application-debuggable" in output.splitlines():
        raise ValueError("La variante de distribución tiene depuración activa")
    subprocess.run([sdk_tool("zipalign"), "-c", "-P", "16", "4", str(path)], check=True)


def validate_candidate_metadata(metadata):
    if (metadata.get("application_id"), metadata.get("version_name"),
            metadata.get("version_code"), metadata.get("file")) != (APP_ID, VERSION, CODE, UNSIGNED):
        raise ValueError("Identidad del manifiesto inesperada")
    for key, pattern in (("source_commit", r"[0-9a-f]{40}"), ("unsigned_sha256", r"[0-9a-f]{64}")):
        if not isinstance(metadata.get(key), str) or not re.fullmatch(pattern, metadata[key]):
            raise ValueError(f"Campo inválido: {key}")


def prepare(apk, out):
    inspect_apk(apk)
    source = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", source):
        raise ValueError("Revisión Git inválida")
    if os.getenv("GITHUB_SHA") and os.environ["GITHUB_SHA"] != source:
        raise ValueError("El checkout no corresponde al SHA del CI")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(apk, out / UNSIGNED)
    data = {"application_id": APP_ID, "version_name": VERSION, "version_code": CODE,
            "source_commit": source, "run_id": os.getenv("GITHUB_RUN_ID"),
            "file": UNSIGNED, "unsigned_sha256": digest(out / UNSIGNED)}
    validate_candidate_metadata(data)
    (out / "candidate.json").write_text(json.dumps(data, indent=2) + "\n")
    print(source, data["unsigned_sha256"])


def sign(candidate, keystore, alias, out, expected_cert=None):
    metadata = json.loads((candidate / "candidate.json").read_text())
    validate_candidate_metadata(metadata)
    if expected_cert is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", expected_cert):
        raise ValueError("Huella del certificado esperada inválida")
    apk = candidate / UNSIGNED
    if digest(apk) != metadata["unsigned_sha256"]:
        raise ValueError("La huella del candidato difiere del manifiesto")
    inspect_apk(apk)
    out.mkdir(parents=True, exist_ok=True)
    final = out / (STEM + ".apk")
    if final.exists():
        raise FileExistsError(final)
    with tempfile.TemporaryDirectory(dir=out) as temporary:
        signed = Path(temporary) / final.name
        # apksigner prompts for private credentials. They stay outside source, arguments and logs.
        subprocess.run([sdk_tool("apksigner"), "sign", "--ks", str(keystore), "--ks-key-alias",
                        alias, "--out", str(signed), str(apk)], check=True)
        proof = subprocess.check_output([sdk_tool("apksigner"), "verify", "--verbose", "--print-certs",
                                        str(signed)], text=True)
        match = re.search(r"^Signer #1 certificate SHA-256 digest: ([0-9a-f]{64})$", proof, re.M | re.I)
        if not match:
            raise ValueError("No se pudo identificar el certificado de firma")
        if expected_cert is not None and match[1].lower() != expected_cert.lower():
            raise ValueError("El certificado no coincide con la entrega anterior")
        inspect_apk(signed)
        metadata.update(file=final.name, signed_sha256=digest(signed), certificate_sha256=match[1].lower())
        signed.replace(final)
    (out / "signed.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(final.name, metadata["signed_sha256"], metadata["certificate_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    build = sub.add_parser("prepare")
    build.add_argument("apk", type=Path)
    build.add_argument("out", type=Path)
    seal = sub.add_parser("sign")
    seal.add_argument("candidate", type=Path)
    seal.add_argument("keystore", type=Path)
    seal.add_argument("alias")
    seal.add_argument("out", type=Path)
    seal.add_argument("--expected-cert", help="SHA-256 del certificado de la entrega anterior")
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.apk, args.out)
    else:
        sign(args.candidate, args.keystore, args.alias, args.out, args.expected_cert)

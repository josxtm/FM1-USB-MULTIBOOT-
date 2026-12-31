"""Generate private, hash-pinned AOT sidecars. Keep the master outside Git."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

def verify(data, expected):
    value = hashlib.sha256(data).hexdigest()
    if value != expected:
        raise ValueError(f"Unexpected SHA-256 {value}")
    return value

source, compiler, dest = map(Path, sys.argv[1:])
raw = source.read_bytes()
print("export", verify(raw, "b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb"))
dsp = gzip.decompress(base64.b64decode(json.loads(raw)["wasm"], validate=True))
print("dsp", verify(dsp, "5fb02aebb600edcc319d58e76e01e8c1115271831ea8e149a2e5ef081060be05"))
print("wamrc", verify(compiler.read_bytes(), "e59d1cd704213f2f46362c200e920a8bdc689023c70c64ca11f640585762658b"))
dest.mkdir(mode=0o700,parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as temp:
    wasm = Path(temp)/"instrument.wasm"
    wasm.write_bytes(dsp)
    for arch, fingerprint in [
        ("x86_64", "089f58a57273812df1bbe3b63eb47d62394e96004a3d397712ecb8118d25bfaf"),
        ("aarch64", "4134df0ffa347221c7d731f4956f21b0ea599791d8945b4889e4388e69e8505c")
    ]:
        out = Path(temp)/"compiled.aot"
        subprocess.run([compiler.resolve(), "--target="+arch, "--cpu=generic",
                        "--bounds-checks=1", "--stack-bounds-checks=1", "--disable-simd",
                        "--opt-level=3", "-o", out, wasm], check=True, stdout=subprocess.PIPE)
        data = out.read_bytes()
        print(arch,len(data),verify(data,fingerprint))
        final = dest/f"FM1-FLOW-LAB-002-0.3.0-{arch}.aot"
        if final.exists():
            verify(final.read_bytes(),fingerprint)
        else:
            with final.open("xb") as f:
                f.write(data)

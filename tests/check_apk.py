"""Inspect a signed lab APK against the privately supplied export."""
import base64
import gzip
import hashlib
import json
import sys
import zipfile
from pathlib import Path

apk = Path(sys.argv[1])
raw = Path(sys.argv[2]).read_bytes()
dsp = gzip.decompress(base64.b64decode(json.loads(raw)["wasm"]))
assert hashlib.sha256(dsp).hexdigest() == "5fb02aebb600edcc319d58e76e01e8c1115271831ea8e149a2e5ef081060be05"
with zipfile.ZipFile(apk) as z:
    assert not z.testzip()
    assert [n for n in z.namelist() if n.startswith("lib/")] == ["lib/arm64-v8a/libflow.so"]
    for n in z.namelist():
        b = z.read(n)
        assert not n.lower().endswith((".wav", ".wasm", ".json", ".p12", ".keystore"))
        assert raw not in b and dsp not in b
    assert hashlib.sha256(raw).hexdigest().encode() in z.read("classes.dex")
    assert z.read("assets/NOTICE.txt").rstrip() == Path("android/NOTICE.txt").read_bytes().rstrip()
    print("ZIP OK, original digest present, no raw export, DSP, WAV or key file, notices match ignoring trailing whitespace")
print(apk.name, apk.stat().st_size, hashlib.sha256(apk.read_bytes()).hexdigest())
if len(sys.argv)>3:
    code=Path(sys.argv[3]).read_bytes()
    pin=hashlib.sha256(code).hexdigest()
    assert pin=="4134df0ffa347221c7d731f4956f21b0ea599791d8945b4889e4388e69e8505c"
    with zipfile.ZipFile(apk) as z:
        dex=z.read("classes.dex")
        lib=z.read("lib/arm64-v8a/libflow.so")
        assert pin.encode() in dex
        for n in z.namelist():
            assert not n.lower().endswith(".aot") and code not in z.read(n)
        assert lib[:5]==b"\x7fELF\x02" and lib[18:20]==b"\xb7\x00"
        for name in ("createSession","releaseSession","requestStop","playNative","enqueue","snapshot"):
            assert name.encode() in dex
            assert ("Java_org_fm1_flowlab_Lab_"+name).encode() in lib
        assert b'Java_org_fm1_flowlab_Lab_render' not in lib
        print("PASS AOT digest in DEX, no AOT payload, six JNI names present, no per-block JNI render, ELF64 AArch64")

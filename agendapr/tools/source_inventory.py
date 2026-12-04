"""Inspect a private original Site export without executing or extracting it.

A successful inventory is integrity evidence, NOT proof of provenance or parity.
Keep the source export and generated inventory private.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import unicodedata
import zipfile

MAX_BYTES = 100 * 1024 * 1024
MAX_FILES = 10000


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def safe_name(name):
    if not name or "\\" in name or ":" in name or any(ord(c) < 32 for c in name):
        raise ValueError("Unsafe member path")
    path = PurePosixPath(name)
    if path.is_absolute() or any(p in ("", ".", "..") for p in name.rstrip("/").split("/")):
        raise ValueError("Unsafe member path")
    return str(path)


def inspect_source(source, entry=None, expected_sha256=None):
    source = Path(source)
    if source.stat().st_size > MAX_BYTES:
        raise ValueError("Export exceeds size limit")
    data = source.read_bytes()
    digest = sha256(data)
    if expected_sha256 is not None:
        if not re.fullmatch(r"[a-fA-F0-9]{64}", expected_sha256):
            raise ValueError("Invalid expected SHA-256")
        if digest != expected_sha256.lower():
            raise ValueError("Export SHA-256 mismatch")
    records = []
    if source.suffix.lower() == ".zip":
        import io
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = archive.infolist()
            if len(members) > MAX_FILES or sum(m.file_size for m in members) > MAX_BYTES:
                raise ValueError("Archive exceeds size limits")
            seen = set()
            for member in members:
                name = safe_name(member.filename)
                key = unicodedata.normalize("NFC", name).casefold()
                if key in seen:
                    raise ValueError("Duplicate or ambiguous path")
                seen.add(key)
                mode = stat.S_IFMT(member.external_attr >> 16)
                if mode not in (0, stat.S_IFREG, stat.S_IFDIR) or (member.flag_bits & 1):
                    raise ValueError("Unsupported archive member")
                if member.is_dir():
                    continue
                payload = archive.read(member)
                if len(payload) != member.file_size:
                    raise ValueError("Archive member size mismatch")
                records.append({"path": name, "bytes": len(payload), "sha256": sha256(payload)})
    elif source.suffix.lower() in (".html", ".htm"):
        records.append({"path": safe_name(source.name), "bytes": len(data), "sha256": digest})
    else:
        raise ValueError("Provide the original ZIP or HTML")
    paths = {r["path"] for r in records}
    if entry is None:
        candidates = sorted(p for p in paths if PurePosixPath(p).name.lower() in ("index.html", "index.htm"))
        if not candidates and source.suffix.lower() in (".html", ".htm"):
            candidates = [source.name]
        if len(candidates) != 1:
            raise ValueError("Specify the actual HTML entry with --entry")
        entry = candidates[0]
    entry = safe_name(entry)
    if entry not in paths or PurePosixPath(entry).suffix.lower() not in (".html", ".htm"):
        raise ValueError("HTML entry missing from export")
    if next(r for r in records if r["path"] == entry)["bytes"] == 0:
        raise ValueError("Empty HTML entry")
    return {
        "schema": 1,
        "export_sha256": digest,
        "expected_digest_matched": expected_sha256 is not None,
        "entry": entry,
        "files": sorted(records, key=lambda r: r["path"]),
        "provenance": "not_verified",
        "dependencies": "not_verified",
        "visual_parity": "not_verified",
        "apk_ready": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--entry")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = inspect_source(args.source, args.entry, args.expected_sha256)
    # Never overwrite the original export or an existing inventory.
    with args.out.open("x", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print("Inventory created; provenance and parity remain unverified.")


if __name__ == "__main__":
    main()

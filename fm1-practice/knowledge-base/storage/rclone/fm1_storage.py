#!/usr/bin/env python3
"""FM1 storage transport. Never downloads firmware from its author or flashes devices."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

DRIVE = "fm1-drive:FM1_FILES/FIRMWARE LAB/01-ORIGINALS"
DROPBOX = "fm1-dropbox:FM1_FILES/FIRMWARE LAB/01-ORIGINALS"
SHA_RE = re.compile(r"[a-f0-9]{64}\Z")
PART_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}\Z")

class Unavailable(Exception):
    pass

class Missing(Unavailable):
    pass

class Conflict(Exception):
    pass

def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def identity(name, version, sha, filename):
    if not SHA_RE.fullmatch(sha):
        raise ValueError("expected lowercase SHA-256")
    for value in (name, version, filename):
        if not PART_RE.fullmatch(value) or value in {".", ".."} or value.endswith("."):
            raise ValueError("unsafe identity component")
    return "/".join((name, version, sha, filename))

class Rclone:
    def __init__(self, timeout=180, executable="rclone"):
        self.timeout = timeout
        self.executable = executable

    def copy(self, source, target, immutable=False):
        args = [self.executable, "copyto", str(source), str(target),
                "--retries", "1", "--low-level-retries", "2",
                "--contimeout", "15s", "--timeout", "60s",
                "--log-level", "ERROR", "--checksum"]
        if immutable:
            args.append("--immutable")
        try:
            # Do not publish provider error text: it can contain private paths or IDs.
            p = subprocess.run(args, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=self.timeout,
                               check=False)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise Unavailable(type(e).__name__) from None
        if p.returncode in (3, 4):
            raise Missing("rclone exit " + str(p.returncode))
        if p.returncode:
            raise Unavailable("rclone exit " + str(p.returncode))

def verify(path, expected):
    if not Path(path).is_file() or digest(path) != expected:
        raise Conflict("SHA-256 mismatch or not a regular file")

class Storage:
    """Single-writer transport. Provider-specific metadata never substitutes for bytes."""
    def __init__(self, transport=None, drive=DRIVE, dropbox=DROPBOX):
        self.transport = transport or Rclone()
        self.backends = {"drive": drive, "dropbox": dropbox}

    def remote(self, provider, key):
        return self.backends[provider].rstrip("/") + "/" + key

    def read(self, provider, key, expected, target):
        self.transport.copy(self.remote(provider, key), target)
        verify(target, expected)

    def store(self, provider, key, expected, source):
        # Read before any write. Only a documented missing-file/dir result permits creation.
        with tempfile.TemporaryDirectory(prefix="fm1-readback-") as work:
            target = Path(work) / "readback.bin"
            try:
                self.read(provider, key, expected, target)
                return "VERIFIED_EXISTING"
            except Missing:
                if target.exists():
                    raise Conflict("unexpected partial file after missing result")
            try:
                self.transport.copy(source, self.remote(provider, key), immutable=True)
            except Unavailable:
                # The provider might have committed the upload before returning an error.
                # A fresh readback can settle it; never issue a blind overwrite.
                try:
                    self.read(provider, key, expected, target)
                    return "VERIFIED_AFTER_WRITE_ERROR"
                except Unavailable:
                    return "WRITE_UNVERIFIED"
            try:
                self.read(provider, key, expected, target)
            except Unavailable:
                return "WRITE_UNVERIFIED"
            return "VERIFIED_NEW"

    def put(self, source, name, version, expected, filename):
        key = identity(name, version, expected, filename)
        source = Path(source)
        if source.is_symlink() or not source.is_file():
            raise ValueError("source must be a regular, non-symlink file")
        results = {"drive": "NOT_ATTEMPTED", "dropbox": "NOT_ATTEMPTED"}
        with tempfile.TemporaryDirectory(prefix="fm1-staging-") as work:
            snapshot = Path(work) / "source.bin"
            shutil.copyfile(source, snapshot)
            verify(snapshot, expected)
            for provider in self.backends:
                try:
                    results[provider] = self.store(provider, key, expected, snapshot)
                except Conflict:
                    results[provider] = "INTEGRITY_CONFLICT"
                    break
                except Unavailable:
                    results[provider] = "UNAVAILABLE"
        verified = [p for p, status in results.items() if status.startswith("VERIFIED")]
        conflict = "INTEGRITY_CONFLICT" in results.values()
        state = ("INTEGRITY_CONFLICT" if conflict else
                 "VERIFIED_DUAL" if len(verified) == 2 else
                 "VERIFIED_PRIMARY" if verified == ["drive"] else
                 "VERIFIED_FALLBACK" if verified == ["dropbox"] else "NO_VERIFIED_COPY")
        return {"operation": "put", "sha256": expected, "key": key,
                "providers": results, "state": state,
                "ok": bool(verified) and not conflict}

    def get(self, destination, name, version, expected, filename):
        key = identity(name, version, expected, filename)
        destination = Path(destination)
        if destination.exists() or destination.is_symlink():
            raise Conflict("destination already exists; no overwrite")
        if not destination.parent.is_dir():
            raise ValueError("destination parent must exist")
        results = {"drive": "NOT_ATTEMPTED", "dropbox": "NOT_ATTEMPTED"}
        for provider in self.backends:
            # Temporary file on same filesystem; hard-link publication is atomic/no-clobber.
            with tempfile.TemporaryDirectory(prefix=".fm1-get-", dir=destination.parent) as work:
                target = Path(work) / "download.bin"
                try:
                    self.read(provider, key, expected, target)
                except Conflict:
                    results[provider] = "INTEGRITY_CONFLICT"
                    return {"operation": "get", "sha256": expected, "key": key,
                            "providers": results, "state": "INTEGRITY_CONFLICT", "ok": False}
                except Unavailable:
                    results[provider] = "UNAVAILABLE"
                    continue
                try:
                    os.link(target, destination)
                except FileExistsError:
                    raise Conflict("destination created concurrently; no overwrite") from None
                results[provider] = "VERIFIED"
                return {"operation": "get", "sha256": expected, "key": key,
                        "providers": results, "state": "VERIFIED_PRIMARY" if provider == "drive"
                        else "VERIFIED_FALLBACK", "ok": True}
        return {"operation": "get", "sha256": expected, "key": key,
                "providers": results, "state": "NO_VERIFIED_COPY", "ok": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("put", "get"))
    parser.add_argument("path", type=Path, help="local source (put) or new output (get)")
    parser.add_argument("--name", required=True, help="stable firmware identifier")
    parser.add_argument("--version", required=True)
    parser.add_argument("--sha256", required=True, help="expected SHA-256 from intake")
    parser.add_argument("--filename", required=True, help="exact original filename")
    args = parser.parse_args()
    try:
        method = getattr(Storage(), args.operation)
        result = method(args.path, args.name, args.version, args.sha256, args.filename)
    except Conflict:
        result = {"ok": False, "state": "INTEGRITY_CONFLICT"}
    except (OSError, ValueError):
        result = {"ok": False, "state": "INVALID_INPUT_OR_LOCAL_ERROR"}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 1

if __name__ == "__main__":
    raise SystemExit(main())

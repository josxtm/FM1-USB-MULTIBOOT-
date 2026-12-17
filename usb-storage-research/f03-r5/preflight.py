"""Private, read-only FWSC identity check. No launcher or automatic flash selection."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

PIN = "2878b35efa4c299225530355460ca1d68fc8649bef69f03d3bc614218e3a8bfd"


def validate(buf):
    if len(buf) != 915844 or hashlib.sha256(buf).hexdigest() != PIN:
        raise ValueError("FWSC identity mismatch")


if __name__ == "__main__":
    profile = json.loads(Path(__file__).with_name("profile.json").read_text())
    if (profile["status"], profile["execution"], profile["flash"]["selected"],
        profile["asset"]["sha256"], profile["asset"]["bytes"]) != (
            "BLOCKED_PROFILE", "NOT_EXECUTED", "UNKNOWN", PIN, 915844):
        raise SystemExit("unexpected profile")
    for size in (915843, 915844, 915845):
        try:
            validate(bytes(size))
        except ValueError:
            print("synthetic negative", size, "REJECTED")
        else:
            raise SystemExit("negative control failed")
    path, = sys.argv[1:]
    if not stat.S_ISREG(os.lstat(path).st_mode):
        raise SystemExit("requires regular file")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise SystemExit("requires regular file")
        data = f.read(915845)
    validate(data)
    print("FWSC", len(data), PIN, flush=True)
    subprocess.run(["./target/debug/examples/preflight"], input=data, timeout=10, check=True)

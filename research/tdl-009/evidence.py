"""TDL-009. POSIX offline receipts. No hardware adapter or write authorization."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile



def require(ok, what):
    if not ok:
        raise ValueError(what)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


class Journal:
    """Single local authority: atomic replacement of a small checksummed journal.
    One advisory writer at a time. Receipts are idempotent and hash-linked.
    Detects accidental damage, not hostile rewrite or rollback to an older valid file.
    """
    def __init__(self, path):
        self.root = Path(path)
        self.root.mkdir(exist_ok=True, parents=True)
        self.path = self.root / "receipts.json"

    def read(self):
        if not self.path.exists():
            return []
        raw = self.path.read_bytes()
        rows = json.loads(raw)
        require(isinstance(rows, list) and rows and encode(rows) == raw, "noncanonical")
        prev, seen = "0"*64, set()
        for row in rows:
            payload = row["payload"]
            require(row["hash"] == digest(encode(payload)) and payload["prev"] == prev, "chain")
            require(payload["id"] not in seen and payload["write_authorized"] is False, "receipt")
            require(payload["evidence"]["write_authorized"] is False, "offline only")
            prev = row["hash"]
            seen.add(payload["id"])
        return rows

    def commit(self, token, obj, interrupt=False):
        require(re.fullmatch("[a-zA-Z0-9_-]{1,80}", token), "id")
        require(obj.get("write_authorized") is False, "offline only")
        with open(self.root/"writer.lock", "ab") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            rows = self.read()
            for row in rows:
                if row["payload"]["id"] == token:
                    require(encode(row["payload"]["evidence"]) == encode(obj), "id conflict")
                    return row["hash"]
            payload = dict(id=token, evidence=obj, write_authorized=False,
                           prev=rows[-1]["hash"] if rows else "0"*64)
            receipt = digest(encode(payload))
            rows.append(dict(hash=receipt, payload=payload))
            data = encode(rows)
            with tempfile.NamedTemporaryFile(dir=self.root, delete=False) as out:
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
            if interrupt:
                # Simula caída entre fsync y replace. El temporal nunca es autoridad.
                raise InterruptedError("before publish")
            os.replace(out.name, self.path)
            fd = os.open(self.root, os.O_DIRECTORY | os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
            require(self.read() == rows, "readback")
            return receipt

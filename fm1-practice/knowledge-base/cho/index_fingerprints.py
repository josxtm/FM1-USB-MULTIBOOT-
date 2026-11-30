"""Read-only fingerprints of complete, validated indexes for incremental consumers."""
import hashlib
import json

from .reporter import write_json
from .router import SECTIONS


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def fingerprint(data, raw):
    # The canonical complete index remains the conservative import gate.
    # Section hashes help locate changes; never authorize skipping other metadata.
    return {"bytes_sha256": sha(raw), "canonical_sha256": sha(canonical(data)),
            "size_bytes": len(raw), "app": data.get("app", "all"),
            "sections": {key: {"count": len(data[key]), "sha256": sha(canonical(data[key]))}
                         for key in (*SECTIONS, "conflicts")},
            "metadata_sha256": sha(canonical({key: value for key, value in data.items()
                                              if key not in (*SECTIONS, "conflicts")}))}


def index_manifest(out, targets, source_commit):
    names = ["all-index.json", "knowledge-index.json",
             *(f"{target}-index.json" for target in sorted(targets))]
    result = {"schema": 1, "source_commit": source_commit, "indexes": {},
              "scope": "Full canonical hashes gate import. Section hashes are diagnostic only."}
    for name in names:
        raw = (out / name).read_bytes()
        data = json.loads(raw)
        result["indexes"][name] = fingerprint(data, raw)
    return result


def publish_manifest(out, targets, source_commit):
    report = index_manifest(out, targets, source_commit)
    write_json(out / "index-fingerprints.json", report)
    return report


def compare_indexes(current, previous):
    if current.get("schema") != 1 or previous.get("schema") != 1:
        raise ValueError("Unsupported index fingerprint schema")
    rows = {}
    for key in sorted(set(current["indexes"]) | set(previous["indexes"])):
        old = previous["indexes"].get(key)
        new = current["indexes"].get(key)
        if old is None:
            state = "added"
        elif new is None:
            state = "removed"
        elif old["canonical_sha256"] == new["canonical_sha256"]:
            state = "unchanged"
        else:
            state = "changed"
        rows[key] = {"state": state,
                     "old_sha256": old["canonical_sha256"] if old else None,
                     "new_sha256": new["canonical_sha256"] if new else None,
                     "changed_sections": [section for section in (*SECTIONS, "conflicts")
                                          if old and new and old["sections"][section] != new["sections"][section]],
                     "metadata_changed": bool(old and new and old["metadata_sha256"] != new["metadata_sha256"])}
    return {"schema": 1, "source_commit": current["source_commit"],
            "baseline_commit": previous["source_commit"], "indexes": rows,
            "scope": "Advisory comparison only; verify full index bytes and provenance before import."}

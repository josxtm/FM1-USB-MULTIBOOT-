"""Conformidad F07: offline, sin acceso a medios, dispositivos o ejecutores."""
import hashlib
import json
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
LIMIT = 32768
SUCCESS = {"DESCRIBED", "READ_VERIFIED", "STAGED", "CSW_OBSERVED", "DURABLE", "CANCELLED"}
FAIL = {"REJECTED", "FAILED", "INDETERMINATE"}
BLOCKED = {"ORIGINAL_FW_RESERVED", "PHYSICAL_RESERVED"}


def require(ok, code):
    if not ok:
        raise ValueError(code)


def pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "DUPLICATE_KEY")
        result[key] = value
    return result


def invalid_constant(_):
    raise ValueError("NONFINITE")


def decode(raw):
    require(len(raw) <= LIMIT, "DOCUMENT_TOO_LARGE")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid_constant)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def validate(kind, obj):
    schema = decode((ROOT / f"{kind}.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    if not Draft202012Validator(schema).is_valid(obj):
        raise ValueError("SCHEMA")


def verify(request_raw, result_raw, capture=None, original_write=None):
    q, r = decode(request_raw), decode(result_raw)
    validate("request", q)
    validate("result", r)
    require(q["request_id"] == r["request_id"] and
            digest(request_raw) == r["request_sha256"], "REQUEST_BINDING")
    profile, family, op = q["profile"], q["identity"]["family"], q["operation"]
    require(r["effective"] == dict(profile=profile, family=family), "NO_FALLBACK")
    state = r["status"]
    allowed = {
        "describe": {"DESCRIBED", "REJECTED", "FAILED"},
        "read_blocks": {"READ_VERIFIED", "REJECTED", "FAILED"},
        "write_a": {"STAGED", "CSW_OBSERVED", "DURABLE"} | FAIL,
        "cancel": {"CANCELLED"} | FAIL,
        "status": {"STAGED", "CSW_OBSERVED", "DURABLE", "CANCELLED"} | FAIL,
    }
    require(state in allowed[op], "OPERATION_STATUS")
    require("receipt" not in r or state == "DURABLE", "NO_EARLY_RECEIPT")
    if profile in BLOCKED:
        require(state == "REJECTED" and r["error"] == "PROFILE_NOT_ADMITTED", "RESERVED")
    if family == "UNKNOWN" and op != "describe" and profile not in BLOCKED:
        err = "IDENTITY_CONFLICT" if q["identity"]["evidence"] == "CONFLICT" else "UNKNOWN_IDENTITY"
        require(state == "REJECTED" and r["error"] == err, "IDENTITY")
    if op in {"write_a", "cancel", "status"} and profile == "SYNTHETIC_RO" and family != "UNKNOWN":
        require(state == "REJECTED" and r["error"] == "CAPABILITY_UNAVAILABLE", "RO_FENCE")
    if state == "DESCRIBED":
        caps = set() if family == "UNKNOWN" else {"usb.storage.synthetic.ro"}
        if family != "UNKNOWN" and profile == "SYNTHETIC_RW_A":
            caps.add("usb.storage.synthetic.rw.a")
        require(set(r["capabilities"]).issubset(caps), "CAPABILITY_ESCALATION")
    if "medium" in q and state in SUCCESS:
        require(q["medium"]["bytes"] % 512 == 0, "GEOMETRY")
        p = q["params"]
        require(p["lba"] + p["blocks"] <= q["medium"]["bytes"] // 512, "OUT_OF_RANGE")
    if state == "READ_VERIFIED":
        a = r["artifact"]
        require(capture is not None and len(capture) == a["bytes"] ==
                q["params"]["blocks"] * 512 and digest(capture) == a["sha256"], "CAPTURE")
    else:
        require(capture is None, "UNEXPECTED_CAPTURE")
    if state == "DURABLE":
        x = r["receipt"]
        w = q if op == "write_a" else original_write
        require(w is not None, "MISSING_ORIGINAL_CONTEXT")
        validate("request", w)
        require(w["operation"] == "write_a" and w["profile"] == profile and
                w["identity"] == q["identity"], "ORIGINAL_CONTEXT")
        for field in ("transaction_id", "prior_generation", "plan_sha256", "view_sha256", "payload_sha256"):
            require(x[field] == w["params"][field], "RECEIPT_BINDING")
        require(x["transaction_id"] == q["params"]["transaction_id"] and
                x["medium_sha256"] == w["medium"]["sha256"] and
                x["generation"] == x["prior_generation"] + 1, "RECEIPT_BINDING")
    return state

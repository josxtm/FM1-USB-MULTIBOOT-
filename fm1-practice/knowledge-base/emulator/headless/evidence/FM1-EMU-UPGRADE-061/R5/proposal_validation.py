"""Offline-only validation of R5 proposal. No engine, queue, dispatcher or admission.
The original planner is executed in a private module namespace only; never modify its
canonical registry. This module has no activation branch and returns no executable plan.
"""
import hashlib
import json
from pathlib import Path
from types import FunctionType, MappingProxyType

PIN = "c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15"
NAME = "native-custom061-felucca-184-r2"
SOURCE = {
    "upstream_commit": "c782d1ea02d02b65b957e5b54378220f407d2886",
    "r2_base": "229af7ef204dbf1cbb08037835c86e75a394679e",
    "r2_archive_sha256": "ba02197175a200384f48313b5dafdd4840d46a63ac94c43ea4b41d590f67e845",
    "patch_sha256": "57b9d39b04f4af722ea2cc93dddfdb18042320cfce9e4d7db760d7a9b655bea0",
    "contract_commit": "ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee",
    "contract_sha256": PIN,
}
CAPS = ["lcd.ppm", "usb.audio.in.s16le", "usb.midi.host_to_device", "usb.midi.bidirectional", "usb.sysex.read", "panel.input"]
GATES = ["H01", "H02", "H03", "H04", "H05", "H06", "ADAPTER_DELTA_AUDIT", "FUNCTIONAL_VALIDATION_AUTHORIZED", "DIRECTION_ACTIVATION_DECISION"]
PROHIBITED = ["fallback", "arbitrary_rpc", "raw_sysex", "usb_reactive_ota", "physical_hardware", "engine_pin_replacement", "host_policy_changes"]


def expected():
    return {
        "schema": "fm1.emulator.profile-proposal/v1", "proposal_id": "FM1-EMU-UPGRADE-061-R5-INTEGRATION",
        "profile": NAME, "state": "DISABLED_PENDING_ADMISSION", "enabled": False,
        "execution_allowed": False, "admission": "NOT_GRANTED", "functional_evidence": "NOT_EXECUTED",
        "source": dict(SOURCE), "mode": "FULL_SYSTEM", "subject_kind": "FWSC",
        "subject_sha256": "fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe", "subject_bytes": 610286,
        "engine_role": "fm1-live-061-r2", "engine_sha256": "77941a74f54efc408e8fc29d4dc801fa3d868cf05abfec41f140e94fb4c46e64", "engine_bytes": 6157432,
        "batch_identity_not_admitted": {"role": "fm1-emu-061-r2", "sha256": "e73392dda925b82f2a614a00891276733d5383f1491e042eabacaa8778c121b7", "bytes": 3768296},
        "adapter_proposal": "native-trace", "adapter_state": "NOT_INTEGRATED",
        "capabilities_proposed": list(CAPS), "capabilities_initial_validation": ["lcd.ppm", "panel.input"],
        "limits_reference": "INHERIT_UNCHANGED_CONTRACT_V1_AND_H01_H06", "required_gates": list(GATES), "prohibited": list(PROHIBITED),
    }


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def parse_proposal(data):
    if not isinstance(data, bytes) or len(data) > 16384:
        raise ValueError("invalid proposal bytes")
    value = json.loads(data.decode("utf-8"), object_pairs_hook=pairs)
    if canonical(value) != canonical(expected()):
        raise ValueError("proposal differs from frozen disabled identity or scope")
    return value


def load_pinned_planner(path):
    source = Path(path).read_bytes()
    if hashlib.sha256(source).hexdigest() != PIN:
        raise ValueError("planner source digest mismatch")
    # Only the exact previously audited, stdlib-only original is evaluated.
    scope = {"__name__": "r5_frozen_reference"}
    exec(compile(source, "lab_contract.py", "exec"), scope)
    return scope


def check_shape(proposal_bytes, request, frozen):
    value = parse_proposal(proposal_bytes)
    if type(request) is not dict or request.get("profile") != NAME:
        raise ValueError("R5 candidate only; no fallback")
    registry = frozen["PROFILES"]
    before = canonical(registry)
    if NAME in registry or tuple(value["capabilities_proposed"]) != registry["native-pcm24-felucca-184"]["capabilities"]:
        raise ValueError("baseline registry or capability drift")
    # Isolated shadow solely to check grammar. Never exported or written to registry.
    candidate = frozen["profile"](value["mode"], value["engine_sha256"], value["subject_sha256"], value["subject_kind"], value["adapter_proposal"], " ".join(value["capabilities_proposed"]), "R5_PROPOSAL_NOT_EVIDENCE")
    shadow = dict(registry)
    shadow[NAME] = candidate
    context = dict(frozen, PROFILES=MappingProxyType(shadow))
    plan_only = FunctionType(frozen["plan"].__code__, context, "r5_shape_only")
    planned = plan_only(request)
    if planned["status"] != "PLANNED_NOT_EXECUTED" or canonical(registry) != before:
        raise RuntimeError("reference planner changed or returned unexpected status")
    # Deliberately discard the plan and all request fields; not an admission envelope.
    return {"status": "PROPOSAL_SHAPE_VALID_DISABLED", "execution_allowed": False,
            "admission": "NOT_GRANTED", "functional_evidence": "NOT_EXECUTED",
            "candidate_profile": NAME, "request_sha256": planned["request_sha256"]}

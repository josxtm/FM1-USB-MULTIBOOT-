"""Pure FM1 request adapter, synthetic planning only; no engine or network I/O."""
import hashlib
import json
from contract import ContractError
from trace_v2 import validate_v2

CENTRAL_COMMIT = "ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee"
MIDI = "usb.midi.host_to_device"
ALLOWED = {MIDI, "lcd.ppm", "lcd.rgb565.derived", "usb.audio.in.s16le",
           "usb.audio.in.s24le", "audio.tap.s16le"}

def prepare(events, *, profile, catalog, planner, duration_ms, origin_ns, capabilities):
    """catalog/planner come from the independently pinned central lab_contract.
    This adapter does not authenticate that dependency or grant admission.
    """
    if type(duration_ms) is not int or not 100 <= duration_ms <= 10000:
        raise ContractError("duration")
    if type(origin_ns) is not int or origin_ns < 0:
        raise ContractError("origin")
    if not isinstance(profile,str) or profile not in catalog:
        raise ContractError("profile")
    p = catalog[profile]
    if p["mode"] != "FULL_SYSTEM":
        raise ContractError("native_only")
    if not isinstance(capabilities,list) or any(not isinstance(c,str) for c in capabilities):
        raise ContractError("capabilities")
    if MIDI not in capabilities or len(set(capabilities)) != len(capabilities) or not set(capabilities) <= ALLOWED.intersection(p["capabilities"]):
        raise ContractError("capabilities")
    notes, raw, active = [], [], set()
    identity, last_seq, last_ns = None, -1, origin_ns
    for item in events:
        if len(notes) >= 64:
            raise ContractError("quota")
        e = validate_v2(item)
        if e["source"] != "SYNTHETIC" or e["direction"] != "TX":
            raise ContractError("synthetic_tx_only")
        key = tuple(e[k] for k in ("run_id","session_id","device_id","port","clock_id"))
        if identity is not None and key != identity:
            raise ContractError("mixed_route_or_clock")
        identity = key
        if e["seq"] <= last_seq or e["mono_ns"] < last_ns:
            raise ContractError("ordering")
        last_seq, last_ns = e["seq"], e["mono_ns"]
        at = (last_ns-origin_ns)//1_000_000
        if at >= duration_ms-40:
            raise ContractError("window")
        b = bytes.fromhex(e["bytes_hex"])
        if len(b)!=3 or b[0]>>4 not in (8,9) or b[1]>127 or b[2]>127:
            raise ContractError("unsupported_midi")
        on = b[0]>>4 == 9
        if on and b[2]==0:
            raise ContractError("note_on_zero_not_byte_equivalent")
        channel, note = (b[0]&15)+1, b[1]
        k=(channel,note)
        if on:
            if k in active: raise ContractError("overlapping_note")
            active.add(k)
        else:
            if k not in active: raise ContractError("unmatched_note_off")
            active.remove(k)
        notes.append(dict(at_ms=at,type="note_on" if on else "note_off",channel=channel,note=note,velocity=b[2],transport="usb"))
        raw.append(e)
    if not notes or active:
        raise ContractError("empty_or_unclosed_notes")
    request=dict(schema="fm1.emulator.test/v1",profile=profile, duration_ms=duration_ms,
                 capabilities=list(capabilities),events=notes,
                 **{k:p[k] for k in ("mode","engine_sha256","subject_sha256","subject_kind")})
    plan=planner(request)
    expected=hashlib.sha256(json.dumps(request,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
    if plan.get("status")!="PLANNED_NOT_EXECUTED" or plan.get("request")!=request or plan.get("request_sha256")!=expected:
        raise ContractError("unexpected_plan")
    return dict(status="PLANNED_SYNTHETIC_ONLY",central_commit=CENTRAL_COMMIT,
                original_trace=raw,origin_ns=origin_ns,request=request,plan=plan)

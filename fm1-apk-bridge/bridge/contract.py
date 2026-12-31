"""FAB_V1: strict, stdlib-only transport validation. NOT an instrument emulator."""
import json

class ContractError(ValueError):
    pass

TRACE_FIELDS = {"schema","run_id","seq","session_id","device_id","port","direction","mono_ns","bytes_hex","source"}
CAPS = ("midi_tx","midi_rx","usb_class","audio_capture","lcd_capture","live_clock")

def validate_trace(obj):
    if not isinstance(obj, dict) or set(obj) != TRACE_FIELDS:
        raise ContractError("fields")
    if obj["schema"] != "FAB_TRACE_V1":
        raise ContractError("schema")
    if any(not isinstance(obj[k],str) or not 1 <= len(obj[k]) <= 128 for k in ("run_id","session_id","device_id")):
        raise ContractError("identity")
    if any(type(obj[k]) is not int or not 0 <= obj[k] < 2**63 for k in ("seq","mono_ns")):
        raise ContractError("sequence_or_clock")
    if type(obj["port"]) is not int or not 0 <= obj["port"] < 65536:
        raise ContractError("port")
    if obj["direction"] not in ("TX","RX") or obj["source"] not in ("SYNTHETIC","REAL_APK_QA","REAL_USB"):
        raise ContractError("direction_or_provenance")
    raw=obj["bytes_hex"]
    if not isinstance(raw,str) or not 2 <= len(raw) <= 8192 or len(raw)%2 or any(c not in "0123456789abcdef" for c in raw):
        raise ContractError("hex")
    return obj

def validate_caps(obj):
    expected={"schema","profile_id","admitted","evidence",*CAPS}
    if not isinstance(obj,dict) or set(obj)!=expected or obj["schema"]!="FAB_CAPS_V1":
        raise ContractError("fields_or_schema")
    if not isinstance(obj["profile_id"],str) or not obj["profile_id"]:
        raise ContractError("profile")
    if type(obj["admitted"]) is not bool or any(type(obj[k]) is not bool for k in CAPS):
        raise ContractError("boolean")
    if not isinstance(obj["evidence"],list) or len(obj["evidence"])>64 or any(not isinstance(v,str) or not v for v in obj["evidence"]):
        raise ContractError("evidence")
    if any(obj[k] for k in CAPS) and (not obj["admitted"] or not obj["evidence"]):
        raise ContractError("capability_without_admission_and_evidence")
    return obj

def read_trace_jsonl(lines,max_events=64):
    if type(max_events) is not int or not 1 <= max_events <= 100000:
        raise ContractError("quota")
    previous={}
    result=[]
    for line in lines:
        if len(result)>=max_events: raise ContractError("quota_exceeded")
        try: event=validate_trace(json.loads(line))
        except (ValueError,TypeError) as exc: raise ContractError("invalid_jsonl_or_trace") from exc
        key=(event["run_id"],event["session_id"])
        if key in previous and event["seq"]<=previous[key]:
            raise ContractError("duplicate_or_out_of_order")
        previous[key]=event["seq"]
        result.append(event)
    return result

"""Plan TD3 logical MIDI without claiming USB, audio or central admission."""
from contract import ContractError
from midi_stream import MidiStream

PROFILE = "td3-mo-logical-rc1"
UPSTREAM_COMMIT = "59dfcca88eea82f6033cb90777523011d39fade8"

def prepare(frames, *, instance_id, channel=0, clock_source="midi_din"):
    if not isinstance(instance_id,str) or not instance_id.strip() or len(instance_id)>128:
        raise ContractError("instance_id")
    if type(channel) is not int or not 0<=channel<=15:
        raise ContractError("channel")
    if clock_source not in ("midi_din","midi_usb"):
        raise ContractError("logical_clock_source")
    if not isinstance(frames,list) or not 1<=len(frames)<=256:
        raise ContractError("frame_count")
    events=[]
    previous=-1
    route=None
    for frame in frames:
        if not isinstance(frame,dict):
            raise ContractError("frame")
        key=tuple(frame.get(k) for k in ("device_id","port","clock_id"))
        if any(v is None for v in key) or (route is not None and key!=route):
            raise ContractError("mixed_route")
        route=key
        ts=frame.get("mono_ns")
        if type(ts) is not int or not previous<=ts<2**63 or ts<0:
            raise ContractError("timestamp")
        previous=ts
        try:
            msg=bytes.fromhex(frame.get("midi_hex",""))
        except (ValueError,TypeError):
            raise ContractError("midi_hex") from None
        parser=MidiStream()
        if parser.feed(msg,ts)!=[(ts,msg)]:
            raise ContractError("complete_message_required")
        parser.finish()
        status=msg[0]
        if status in (0xf8,0xfa,0xfb,0xfc):
            pass
        elif status>>4 in (8,9,11,14) and status&15==channel:
            if status>>4==11 and msg[1] not in (74,120,123):
                raise ContractError("unsupported_td3_cc")
        else:
            raise ContractError("unsupported_td3_message")
        events.append({"mono_ns":ts,"midi_hex":msg.hex(),"logical_source":clock_source})
    return {"status":"PLANNED_TD3_LOGICAL_ONLY","profile":PROFILE,
            "upstream_commit":UPSTREAM_COMMIT,"instance_id":instance_id,
            "channel":channel,"events":events,"physical_usb":False,
            "audio_executed":False,"fm1_v1_eligible":False}

def evaluate(plan, *, model_factory):
    """Injected trusted RC1 MidiInput factory; new isolated model on each call.
    Caller must verify upstream checkout separately. Never used for live dispatch.
    """
    if not isinstance(plan,dict) or plan.get("status")!="PLANNED_TD3_LOGICAL_ONLY":
        raise ContractError("plan_status")
    # Revalidate on execution; do not trust a serialized plan.
    events=plan.get("events")
    if not isinstance(events,list) or not events:
        raise ContractError("events")
    source=events[0].get("logical_source")
    reconstructed=prepare([dict(e,device_id="logical",port=0,clock_id="local") for e in events],
                          instance_id=plan.get("instance_id"),channel=plan.get("channel"),clock_source=source)
    if reconstructed!=plan:
        raise ContractError("plan_mismatch")
    config=bytearray.fromhex("00000c02020001020060")
    config[1]=plan["channel"]
    config[8]=1 if source=="midi_din" else 2
    model=model_factory(config)
    states=[]
    for event in events:
        state=model.receive(bytes.fromhex(event["midi_hex"]),source)
        states.append({"mono_ns":event["mono_ns"],"state":state})
    return {"status":"LOGICAL_MODEL_EVALUATED_ONLY","instance_id":plan["instance_id"],
            "states":states,"audio_executed":False,"physical_usb":False}

"""Offline synthetic trace to complete MIDI and native UMP, with raw provenance retained."""
from contract import ContractError
from trace_v2 import read_session
from midi_stream import MidiStream


def convert_batch(lines, *, run_id, session_id, routes, codec):
    if not isinstance(routes, (set, frozenset)) or not 1 <= len(routes) <= 64:
        raise ContractError('routes')
    raw=read_session(lines,run_id=run_id,session_id=session_id,routes=routes,max_events=64)
    parsers={}
    frames=[]
    for event in raw:
        if event['source']!='SYNTHETIC' or event['direction']!='TX':
            raise ContractError('synthetic_tx_only')
        key=(event['device_id'],event['port'],event['clock_id'])
        route=key[:2]
        if route in parsers and parsers[route][0]!=key[2]:
            raise ContractError('route_clock_changed')
        if route not in parsers:
            parsers[route]=(key[2],MidiStream())
        for ts,msg in parsers[route][1].feed(bytes.fromhex(event['bytes_hex']),event['mono_ns']):
            if len(frames)>=256:
                raise ContractError('frame_quota')
            packets=codec.encode(msg)
            if codec.decode(packets)!=msg:
                raise ContractError('roundtrip_mismatch')
            frames.append(dict(device_id=route[0],port=route[1],clock_id=key[2],completion_seq=event['seq'],mono_ns=ts,midi_hex=msg.hex(),ump_words=[[f'{word:08x}' for word in packet] for packet in packets]))
    for _,parser in parsers.values():
        parser.finish()
    return dict(status='SYNTHETIC_NATIVE_CONVERSION_ONLY',original_trace=raw,frames=frames)

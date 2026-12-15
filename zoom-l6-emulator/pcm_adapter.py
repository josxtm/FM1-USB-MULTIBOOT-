"""Offline verified audio-file adapter; does not execute source engines."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import wave
import numpy as np
from scipy.signal import resample_poly

FORMATS = {'s16le': 2, 's24le': 3, 's32le': 4, 'f32le': 4}
FIELDS = {'channel', 'path', 'sha256', 'container', 'format', 'rate', 'lanes', 'frames', 'map', 'gain', 'offset_frames'}

def check(ok, message):
    if not ok:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi

def convert(spec):
    check(type(spec) is dict and set(spec) == FIELDS, 'invalid source fields')
    ch, rate, lanes, frames, fmt = (spec[k] for k in ('channel', 'rate', 'lanes', 'frames', 'format'))
    check(integer(ch, 1, 6) and integer(rate, 8000, 192000) and integer(lanes, 1, 2), 'invalid channel/rate/lanes')
    check(integer(frames, 1, rate*60) and fmt in FORMATS, 'invalid frames/format')
    check(spec['container'] in ('raw', 'wav'), 'invalid container')
    mapping, gain, offset = (spec[k] for k in ('map', 'gain', 'offset_frames'))
    check(type(mapping) is list and len(mapping) == (1 if ch <= 2 else 2) and all(integer(i, 0, lanes-1) for i in mapping), 'explicit lane mapping required')
    check(type(gain) in (float, int) and math.isfinite(gain) and 0 <= gain <= 1, 'gain must be explicit, 0..1')
    check(integer(offset, 0, 48000*60-1), 'invalid offset')
    size = frames*lanes*FORMATS[fmt]
    path = Path(spec['path'])
    check(path.is_file() and path.stat().st_size <= size+65536, 'missing or oversized file')
    with path.open('rb') as f:
        raw = f.read(size+65537)
    check(len(raw) <= size+65536 and digest(raw) == spec['sha256'], 'source hash mismatch')
    source_hash = digest(raw)
    if spec['container'] == 'wav':
        import io
        check(fmt != 'f32le', 'float WAV unsupported; provide raw f32le')
        with wave.open(io.BytesIO(raw), 'rb') as w:
            check((w.getframerate(), w.getnchannels(), w.getnframes(), w.getsampwidth(), w.getcomptype()) == (rate, lanes, frames, FORMATS[fmt], 'NONE'), 'WAV metadata mismatch')
            raw = w.readframes(frames)
    check(len(raw) == size, 'PCM length mismatch')
    if fmt == 's24le':
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        n = a[:,0] | (a[:,1]<<8) | (a[:,2]<<16)
        x = ((n ^ 0x800000) - 0x800000).astype(np.float64)/8388608
    else:
        dtype, scale = {'s16le': ('<i2',32768), 's32le': ('<i4',2147483648), 'f32le': ('<f4',1)}[fmt]
        x = np.frombuffer(raw,dtype=dtype).astype(np.float64)/scale
    check(np.isfinite(x).all() and np.max(np.abs(x)) <= 1, 'invalid or overrange input')
    x = x.reshape(frames, lanes)[:,mapping]*gain
    if rate != 48000:
        d = math.gcd(rate,48000)
        x = resample_poly(x,48000//d,rate//d,axis=0)
    check(len(x)+offset <= 48000*60, 'output duration quota')
    check(np.isfinite(x).all() and np.max(np.abs(x)) <= 1, 'resampling overrange; reduce explicit gain')
    if ch <= 2:
        x = np.repeat(x,2,axis=1)
    x = np.pad(x,((offset,0),(0,0))).astype('<f4')
    return ch, x.tobytes(), {'channel':ch,'source_sha256':source_hash,'source_format':fmt,'source_container':spec['container'],'source_rate':rate,'source_lanes':lanes,'source_frames':frames,'lane_map':mapping,'gain':gain,'offset_frames':offset,'output_frames':len(x),'output_sha256':digest(x.tobytes())}

def prepare(sources, output):
    check(type(sources) is list and 1 <= len(sources) <= 6, 'source count')
    converted = [convert(s) for s in sources]
    check(len({c for c,_,_ in converted}) == len(converted), 'duplicate destination')
    # QEMU shares one loop cursor; shorter channels would be zero-padded by the guest model.
    check(len({r['output_frames'] for _,_,r in converted}) == 1, 'incompatible loop lengths after conversion; align inputs explicitly')
    output = Path(output)
    output.mkdir(mode=0o700, exist_ok=False)
    try:
        for ch, data, receipt in converted:
            path = output/f'channel-{ch}.f32'
            path.write_bytes(data)
            check(digest(path.read_bytes()) == receipt['output_sha256'], 'output readback mismatch')
        result = {'schema':'zoom.l6.pcm.prepare/v1','status':'PREPARED_NOT_EXECUTED','rate':48000,'format':'f32le','lanes':2,'sources':[r for _,_,r in converted]}
        (output/'receipt.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    except BaseException:
        shutil.rmtree(output)
        raise
    return result

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path)
    p.add_argument('output',type=Path)
    a = p.parse_args()
    print(json.dumps(prepare(json.loads(a.manifest.read_text()),a.output),sort_keys=True))

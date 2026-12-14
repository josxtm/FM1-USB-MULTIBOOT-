"""Read-only verifier for successful DJAV WASM v1 receipts. Never launches an engine."""
import argparse
import hashlib
import json
import math
import os
import re
import stat
import struct
import sys
from contextlib import contextmanager

from lab_contract import KIT_SHA256, WASM_MODES, canonical, plan, unique_pairs

MAX_JSON = 65536
MAX_FRAMES = 445000
MAX_MEMORY = 512 * 1024 * 1024
PIXELS = 240 * 240
LCD_NAMES = {'lcd.rgb565.native', 'lcd.frame'}
PCM = 'audio.tap.f32le'
ARTIFACTS = dict.fromkeys(LCD_NAMES, 'lcd.rgb565le') | {PCM: 'tap.stereo.f32le'}
FLASH = {'workbench-v14': 536576, 'sloop-wasm': 458752, 'felucca-wasm': 458752,
         'pocket-v15': 1048576}
ROUTES = {'workbench-v14': 'Workbench APP/HAL MIDI',
          'sloop-wasm': 'HOST_WASM HAL USB-MIDI packet injection; no bus',
          'felucca-wasm': 'HOST_WASM HAL USB-MIDI packet injection; no bus',
          'pocket-v15': 'virtual DIN UART'}
PANEL = {'button', 'key', 'encoder'}
FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC


def need(test, message):
    if not test:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def is_sha(value):
    return isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value) is not None


def integer(value, minimum, maximum):
    return type(value) is int and minimum <= value <= maximum


def number(value, minimum, maximum):
    # Bound before float conversion so a huge JSON integer cannot overflow math.isfinite.
    return type(value) in (int, float) and minimum <= value <= maximum and math.isfinite(value)


def exact(obj, names, message):
    need(type(obj) is dict and obj.keys() == set(names.split()), message)


@contextmanager
def directory(path, parent=None):
    fd = os.open(path, FLAGS | os.O_DIRECTORY, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def only_entries(fd, expected, message):
    remaining = set(expected)
    # Reject the first surplus path; do not materialize an unbounded directory listing.
    with os.scandir(fd) as entries:
        for item in entries:
            need(item.name in remaining, message)
            remaining.remove(item.name)
    need(not remaining, message)


def read_at(parent, path, limit):
    fd = os.open(path, FLAGS, dir_fd=parent)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and 0 < before.st_size <= limit, 'invalid file type or size quota')
        # A regular-file read is bounded even when a file changes after the first fstat.
        with os.fdopen(fd, 'rb', closefd=False) as f:
            data = f.read(limit + 1)
        after = os.fstat(fd)
        need(len(data) == before.st_size <= limit and
             (before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
             (after.st_size, after.st_mtime_ns, after.st_ctime_ns), 'file changed while reading')
        return data
    finally:
        os.close(fd)


def decode(blob):
    def invalid(_):
        raise ValueError('nonfinite JSON value')
    try:
        return json.loads(blob, object_pairs_hook=unique_pairs, parse_constant=invalid)
    except (UnicodeError, RecursionError) as exc:
        raise ValueError('invalid JSON encoding or depth') from exc


def artifact(info, name, directory_fd):
    exact(info, 'path bytes sha256', 'invalid artifact fields')
    need(info['path'] == 'artifacts/' + name and is_sha(info['sha256']), 'invalid artifact path or digest')
    maximum = PIXELS * 2 if name.endswith('rgb565le') else MAX_FRAMES * 8
    need(integer(info['bytes'], 1, maximum), 'artifact quota exceeded')
    data = read_at(directory_fd, name, maximum)
    need(len(data) == info['bytes'] and sha(data) == info['sha256'], 'artifact size or hash mismatch')
    return data


def verify_lcd(item, fd):
    exact(item, 'status artifact width height format nonuniform revision', 'invalid LCD metadata')
    need(item['status'] == 'CAPTURE_VERIFIED' and (item['width'], item['height'], item['format']) ==
         (240,240,'RGB565LE') and type(item['width']) is int and type(item['height']) is int
         and integer(item['revision'], 0, 0xffffffff), 'invalid LCD geometry, format or revision')
    data = artifact(item['artifact'], 'lcd.rgb565le', fd)
    need(len(data) == 2 * PIXELS, 'invalid LCD payload size')
    pixel = data[:2]
    uniform = data == pixel * PIXELS
    need(type(item['nonuniform']) is bool and item['nonuniform'] != uniform, 'LCD uniformity mismatch')
    return {'bytes':len(data), 'sha256':sha(data), 'nonuniform':not uniform, 'revision':item['revision']}


def verify_pcm(item, fd, r, virtual_ms):
    exact(item, 'status artifact rate_hz channels frames peak tap', 'invalid PCM metadata')
    need(item['status'] == 'CAPTURE_VERIFIED' and type(item['rate_hz']) is int and
         type(item['channels']) is int and (item['rate_hz'],item['channels']) == (44100,2)
         and item['tap'] == 'digital render, not USB or analog output', 'invalid digital tap format')
    frames = item['frames']
    need(integer(frames, 1, MAX_FRAMES), 'invalid PCM frame quota')
    if r['mode'] == 'HOST_WASM':
        expected = ((r['duration_ms']*44100 + 127999)//128000) * 128
        need(frames == expected, 'HOST_WASM PCM duration mismatch')
    else:
        # Guest startup can yield no frames; the 100 ms allowance is a quota, not an external clock claim.
        need(frames <= math.ceil((virtual_ms+100)*44.1), 'FULL_SYSTEM_WASM PCM duration quota')
    data = artifact(item['artifact'], 'tap.stereo.f32le', fd)
    need(len(data) == frames*8, 'PCM length does not match frames')
    peak = 0.0
    for (sample,) in struct.iter_unpack('<f', data):
        need(math.isfinite(sample), 'PCM contains a nonfinite sample')
        peak = max(peak, abs(sample))
    need(number(item['peak'], 0, 3.403e38) and item['peak'] == peak, 'PCM peak mismatch')
    return {'bytes':len(data), 'sha256':sha(data), 'frames':frames, 'peak':peak, 'rate_hz_nominal':44100}


def verify_events(kind, item, r, t):
    exact(item, 'status events route limitation', 'invalid event receipt fields')
    panel = kind == 'panel.input'
    expected = [(i,e) for i,e in enumerate(r['events']) if (e['type'] in PANEL) == panel]
    need(item['status'] == ('DISPATCHED' if expected else 'NOT_EXERCISED') and
         item['route'] == ('virtual panel' if panel else ROUTES[r['profile']]) and
         item['limitation'] == 'dispatch is not a response oracle', 'invalid event status, mode or route')
    need(type(item['events']) is list and len(item['events']) == len(expected), 'event count mismatch')
    observed = {}
    for pair, row in zip(expected, item['events']):
        i,e = pair
        exact(row, 'index type requested_ms applied_ms has_following_quantum', 'invalid event row')
        need(integer(row['index'],i,i) and row['type'] == e['type'] and
             integer(row['requested_ms'],e['at_ms'],e['at_ms']), 'event identity mismatch')
        applied = row['applied_ms']
        need(number(applied,e['at_ms'],t) and
             type(row['has_following_quantum']) is bool and
             row['has_following_quantum'] == (applied < r['duration_ms']),
             'event timing mismatch')
        observed[i] = applied
    return observed


def verify_flash(item, profile):
    exact(item, 'status bytes before_sha256 after_sha256 changed before_revision after_revision limitation',
          'invalid flash receipt fields')
    need(item['status'] == 'RESTORE_VERIFIED' and integer(item['bytes'], FLASH[profile], FLASH[profile]) and
         is_sha(item['before_sha256']) and is_sha(item['after_sha256']) and
         type(item['changed']) is bool and item['changed'] == (item['before_sha256'] != item['after_sha256']) and
         integer(item['before_revision'], 0, 0xffffffff) and integer(item['after_revision'], 0, 0xffffffff) and
         item['limitation'] == 'fresh instance restores exact bytes; no claim of semantic project compatibility',
         'invalid flash summary')
    return 'RECORDED_ONLY_NO_SNAPSHOT'


def verify_wasm_receipt(root, request, *, expected_receipt_sha256=None):
    """For CODEXJOS --verify-only. ValueError/OSError = reject, never a fallback or execution.

    The optional pin must come from an independent trusted record, not from this directory.
    It binds the receipt and, through it, the two digital captures; it is not a signature.
    """
    p = plan(request)
    r = p['request']
    need(r['mode'] in WASM_MODES and r['profile'] in FLASH, 'WASM verifier does not handle this profile')
    need(expected_receipt_sha256 is None or is_sha(expected_receipt_sha256), 'invalid expected receipt pin')
    with directory(root) as run_fd:
        only_entries(run_fd, {'receipt.json', 'artifacts'}, 'unexpected run directory entries')
        blob = read_at(run_fd, 'receipt.json', MAX_JSON)
        receipt_sha = sha(blob)
        need(expected_receipt_sha256 is None or receipt_sha == expected_receipt_sha256, 'receipt pin mismatch')
        m = decode(blob)
        host = r['mode'] == 'HOST_WASM'
        fields = ('schema profile mode request_sha256 capabilities status isolation limitation virtual_ms timing '
                  'memory_bytes engine_sha256 subject_sha256' + (' kit_sha256' if host else ''))
        exact(m, fields, 'invalid WASM receipt fields')
        for k in ('schema','profile','mode','request_sha256'):
            need(m[k] == p[k], 'receipt request identity mismatch: '+k)
        for k in ('engine_sha256','subject_sha256'):
            need(m[k] == r[k], 'receipt binary identity mismatch: '+k)
        if host:
            need(m['kit_sha256'] == KIT_SHA256, 'receipt kit identity mismatch')
        need(m['status'] == 'CAPTURE_VERIFIED' and m['isolation'] == 'NOT_CERTIFIED' and
             m['limitation'] == 'Digital capture only; no physical or cross-tenant claim', 'receipt is not an eligible digital capture')
        t = m['virtual_ms']
        need(number(t,r['duration_ms'],r['duration_ms']+100) and
             integer(m['memory_bytes'],65536,MAX_MEMORY) and m['memory_bytes']%65536==0, 'runtime quota or clock mismatch')
        if host:
            end = ((r['duration_ms']*44100+127999)//128000)*128*1000/44100
            need(abs(t-end)<1e-6 and m['timing']=='44.1 kHz render clock / 128-frame quantum', 'HOST_WASM clock mismatch')
        else:
            need(type(t) is int and m['timing']=='Pocket emulator clock / render quantum; UART queues bytes at nominal serial rate',
                 'FULL_SYSTEM_WASM clock mismatch')
        caps = m['capabilities']
        need(type(caps) is dict and caps.keys() == set(r['capabilities']), 'receipt capabilities mismatch')
        inspected, observed = {}, {}
        with directory('artifacts',run_fd) as out:
            only_entries(out, {ARTIFACTS[k] for k in caps if k in ARTIFACTS}, 'unexpected artifact entries')
            aliases = LCD_NAMES & caps.keys()
            if aliases:
                first = sorted(aliases)[0]
                value = verify_lcd(caps[first],out)
                for k in sorted(aliases):
                    need(canonical(caps[k]) == canonical(caps[first]), 'conflicting LCD aliases')
                    inspected[k] = value
            if PCM in caps:
                inspected[PCM] = verify_pcm(caps[PCM],out,r,t)
        for cap in ('panel.input','midi.virtual.input'):
            if cap in caps:
                observed.update(verify_events(cap,caps[cap],r,t))
        times = [observed[i] for i in sorted(observed)]
        need(times == sorted(times), 'event receipt order mismatch')
        reported = {}
        if 'boot.observed' in caps:
            item = caps['boot.observed']
            exact(item, 'status frames lcd_revision', 'invalid boot receipt fields')
            need(item['status']=='OBSERVED' and integer(item['frames'],1,MAX_FRAMES) and integer(item['lcd_revision'],1,0xffffffff), 'invalid boot summary')
            if PCM in inspected:
                need(item['frames']==inspected[PCM]['frames'], 'boot frames mismatch with captured PCM')
            if aliases:
                need(value['nonuniform'] and item['lcd_revision']==value['revision'], 'boot mismatch with captured LCD')
            reported['boot.observed'] = 'CHECKED_AGAINST_AVAILABLE_ARTIFACT_METADATA'
        if 'flash.roundtrip' in caps:
            reported['flash.roundtrip'] = verify_flash(caps['flash.roundtrip'],r['profile'])
        for cap in ('panel.input','midi.virtual.input'):
            if cap in caps:
                reported[cap] = 'DISPATCH_LOG_ONLY' if caps[cap]['events'] else 'NOT_EXERCISED'
    return {'schema':p['schema'], 'status':'RECEIPT_VERIFIED', 'profile':r['profile'], 'mode':r['mode'],
            'request_sha256':p['request_sha256'], 'receipt_sha256':receipt_sha,
            'provenance':'PIN_MATCHED_NOT_SIGNED' if expected_receipt_sha256 else 'UNANCHORED_LOCAL_INTEGRITY',
            'artifact_count':len({ARTIFACTS[k] for k in inspected}), 'artifacts':inspected,
            'recorded_only':reported, 'physical':'NOT_EXECUTED', 'isolation':'NOT_CERTIFIED'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request')
    parser.add_argument('--root',required=True)
    parser.add_argument('--receipt-sha256')
    args=parser.parse_args()
    try:
        result=verify_wasm_receipt(args.root, decode(read_at(None,args.request,MAX_JSON)),
                                   expected_receipt_sha256=args.receipt_sha256)
    except (ValueError,OSError) as exc:
        # Avoid leaking private absolute paths from OS exceptions.
        detail=str(exc) if isinstance(exc,ValueError) else type(exc).__name__
        print(json.dumps({'status':'REJECTED','reason':detail}),file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

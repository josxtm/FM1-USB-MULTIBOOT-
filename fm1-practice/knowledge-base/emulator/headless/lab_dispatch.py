"""Pinned native and WASM dispatcher. Only run on trusted single-user Linux lab workers."""
import argparse
import json
import re
import wave
from pathlib import Path

from lab_contract import (DUPLEX, HELLO, MIDI, PANEL, PCM24_ENGINES, S16, S24, TAP, TETHER,
                          V15, WASM_MODES, canonical, plan, unique_pairs)
from lab_native import QUERIES, check_inputs, digest, native_shot, scripts, settings
from pcm_capture import decode, write_capture
from verify_pcm24 import USB_SAVE, check_snapshot, signal_stats

HEADER = b'P6\n240 240\n255\n'
ISOLATION = dict(readonly_inputs=True, network_changed=True, loopback=True,
                 interfaces=['lo'], main_routes=0, external_route=False)
OK = 'CAPTURE_VERIFIED'


def note_script(events):
    return scripts(events, [])[0]


def read_json(path):
    return json.loads(path.read_text(), object_pairs_hook=unique_pairs)


def artifact(directory, rel):
    path = directory/rel
    if (directory.resolve() not in path.resolve().parents or
            path.resolve() != directory.resolve()/rel or not path.is_file()):
        raise ValueError('invalid artifact path')
    return dict(bytes=path.stat().st_size, sha256=digest(path), path=rel)


def evidence(directory, rel, manifest):
    item = artifact(directory, rel)
    if manifest['files'].get(rel) != {k: item[k] for k in ('bytes', 'sha256')}:
        raise ValueError('artifact manifest mismatch')
    return item


def lcd(directory, m, caps, create):
    item = evidence(directory, 'work/lcd.ppm', m)
    raw = (directory/item['path']).read_bytes()
    if not raw.startswith(HEADER) or len(raw) != len(HEADER) + 240*240*3:
        raise ValueError('invalid LCD capture')
    result = {}
    if 'lcd.ppm' in caps:
        result['lcd.ppm'] = dict(status=OK, artifact=item, width=240, height=240)
    if 'lcd.rgb565.derived' in caps:
        rgb = raw[len(HEADER):]
        data = b''.join(((r >> 3) << 11 | (g >> 2) << 5 | b >> 3).to_bytes(2, 'little')
                        for r, g, b in zip(rgb[0::3], rgb[1::3], rgb[2::3]))
        target = directory/'lcd.derived.rgb565'
        if create:
            with target.open('xb') as f:
                f.write(data)
        derived = artifact(directory, target.name)
        if target.read_bytes() != data:
            raise ValueError('derived LCD mismatch')
        result['lcd.rgb565.derived'] = dict(status=OK, artifact=derived, source=item,
                                           width=240, height=240, byte_order='little')
    return result


def audio(directory, m, cap, create):
    log = directory/'engine.log'
    legacy = evidence(directory, 'usb.raw', m)
    if m['engine_sha256'] not in PCM24_ENGINES:
        matches = [match.groups() for line in log.read_text().splitlines()
                   if (match := USB_SAVE.match(line))]
        if len(matches) != 1 or cap != S16:
            raise ValueError('ambiguous USB format evidence')
        ch, rate, samples, packets, empty, underruns = map(int, matches[0])
        if ((ch, rate) != (2, 44100) or samples < 2 or samples % 2 or
                legacy['bytes'] != samples * 2 or not 0 <= underruns <= empty < packets):
            raise ValueError('invalid USB capture')
        return dict(status=OK, artifact=legacy, rate_hz=rate, channels=ch, frames=samples//2,
                    packets=packets, empty=empty, underruns=underruns, valid_bits=16)

    out = directory/'trace'
    if create:
        write_capture(log, out)
    items = {ext: artifact(directory, 'trace/usb.' + ext) for ext in ('pcm', 'wav', 'json')}
    with log.open() as lines:
        raw, meta = decode(lines)
    width = 3 if cap == S24 else 2
    if ((meta['channels'], meta['rate_hz'], meta['sample_bytes']) != (2, 44100, width)
            or meta != read_json(out/'usb.json') or raw != (out/'usb.pcm').read_bytes()):
        raise ValueError('trace format or data mismatch')
    save = check_snapshot(log, meta)
    with wave.open(str(out/'usb.wav'), 'rb') as wav:
        if (wav.getparams()[:4] != (2, width, 44100, meta['frames'])
                or wav.readframes(meta['frames']+1) != raw):
            raise ValueError('WAV mismatch')
    if cap == S24 and legacy['bytes'] != 0:
        raise ValueError('unexpected legacy V15 samples')
    if cap == S16 and raw != (directory/'usb.raw').read_bytes():
        raise ValueError('candidate PCM16 mismatch')
    return dict(status=OK, artifact=items['pcm'], wav=items['wav'], metadata=items['json'],
                legacy=legacy, signal=signal_stats(raw) if cap == S24 else None,
                empty=save['empty'], underruns=save['underruns'], **meta)


def bus_payload(frames):
    return bytes.fromhex(' '.join(frames).replace(',', ''))


def midi_packets(messages):
    # USB-MIDI on cable zero, including SysEx end CIN and padding.
    packets = bytearray()
    for _, h in messages:
        message = bytes.fromhex(h)
        for i in range(0, len(message), 3):
            block = message[i:i+3]
            cin = message[0] >> 4
            if message[0] == 0xf0:
                cin = 4 + len(block) if block[-1] == 0xf7 else 4
            packets.append(cin)
            packets.extend(block.ljust(3, b'\x00'))
    return packets


def usb_events(text, m, caps):
    # v0.6.0 logs the host request before sending, and OUT only on device ACK.
    messages = re.findall(r'^\[\s*(\d+) ms\] usb (out|in): +([0-9a-f ]+)$', text, re.M)
    sent = [[int(t), h.replace(' ', '')] for t, d, h in messages if d == 'out']
    received = [[int(t), h.replace(' ', '')] for t, d, h in messages if d == 'in']
    wanted = m['usb_events']
    if len(sent) != len(wanted) or any(
            t < start or t >= m['duration_ms'] or h != expected
            for (t, h), (start, expected) in zip(sent, wanted)):
        raise ValueError('USB send mismatch')
    frames = re.findall(r'^usb +\d+: OUT \[([0-9a-f, ]+)\]$', text, re.M)
    incoming = re.findall(r'^usb +\d+: IN \[([0-9a-f, ]+)\]$', text, re.M)
    totals = re.findall(r'^usb: .*?, (\d+) packets out, (\d+) in$', text, re.M)
    if totals != [(str(len(frames)), str(len(incoming)))] or (received and not incoming):
        raise ValueError('USB counters mismatch')
    if bus_payload(frames) != midi_packets(wanted):
        raise ValueError('USB acknowledgement mismatch')
    if bus_payload(incoming) != midi_packets(received):
        raise ValueError('USB return mismatch')
    result = {}
    for cap in caps:
        if cap in QUERIES:
            query, reply = QUERIES[cap]
            replies = [(t, h) for t, h in received if h.startswith('f0')]
            start = next(t for t, h in sent if h == query)
            if len(replies) != 1 or replies[0][1] != reply or replies[0][0] < start:
                raise ValueError('unexpected SysEx reply')
            result[cap] = dict(status=OK, request=query, response=reply, response_ms=replies[0][0])
    if PANEL in caps:
        on, off = ('902f5a', '802f64') if m['firmware_sha256'] == V15 else ('903c64', '803c00')
        observed = [(t, h) for t, h in received if h in (on, off)]
        if [h for _, h in observed] != [on, off] or observed[0][0] < 1350 or observed[1][0] < 1550:
            raise ValueError('virtual key did not produce expected MIDI pair')
        panel = dict(status=OK, key_id=21, midi_pair=[on, off])
        if m['firmware_sha256'] == TETHER:
            linked = HELLO in caps
            controls = ['9f077f', '8f0700', 'bf1441'] if linked else ['992964', '892900', 'b04a42']
            if [h for t, h in received if t >= 1650] != controls:
                raise ValueError('Tether controls mismatch')
            panel.update(button_id=7, encoder_0_steps=1, linked=linked, controls=controls)
        result[PANEL] = panel
    for cap in (MIDI, DUPLEX):
        if cap in caps:
            result[cap] = dict(status=OK, sent=sent, acknowledged_packets=len(frames),
                               received=received, received_packets=len(incoming))
    return result


def collect(directory, request, keys, *, create=False):
    directory = Path(directory)
    m = read_json(directory/'manifest.json')
    expected = settings(request)
    if keys != expected['keys'] or any(m.get(k) != v for k, v in expected.items()):
        raise ValueError('execution manifest mismatch')
    caps = set(request['capabilities'])
    results = {}
    if {'lcd.ppm', 'lcd.rgb565.derived'} & caps:
        results.update(lcd(directory, m, caps, create))
    if m['usb'] or TAP in caps:
        evidence(directory, 'engine.log', m)
    for cap in caps & {S16, S24}:
        results[cap] = audio(directory, m, cap, create)
    if TAP in caps:
        item = evidence(directory, 'frames/audio.raw', m)
        if (not item['bytes'] or item['bytes'] % 4 or
                not re.search(r'^recorded \d+ frames -> frames/ \+ frames/audio.raw$',
                              (directory/'engine.log').read_text(), re.M)):
            raise ValueError('invalid DAC tap')
        results[TAP] = dict(status=OK, artifact=item, frames=item['bytes']//4,
                            channels=2, rate_hz=44118, valid_bits=16, source='emulated DAC')
    if m['usb_events'] or PANEL in caps:
        results.update(usb_events((directory/'engine.log').read_text(), m, caps))
    if set(results) != caps:
        raise ValueError('incomplete evidence')
    return results


def success(root, p, *, create=False):
    directory = root/'run'
    manifest = artifact(directory, 'manifest.json')
    m = read_json(directory/'manifest.json')
    if (m.get('isolation') != ISOLATION or directory.is_symlink()
            or m.get('request_sha256') != p['request_sha256']):
        raise ValueError('missing isolation evidence')
    for rel in m['files']:
        evidence(directory, rel, m)
    r = p['request']
    results = collect(directory, r, settings(r)['keys'], create=create)
    return dict(schema=p['schema'], profile=p['profile'], mode=p['mode'], adapter=p['adapter'],
                request_sha256=p['request_sha256'], engine_sha256=r['engine_sha256'],
                subject_sha256=r['subject_sha256'], status=OK, capabilities=results,
                run_path='run', manifest=manifest, isolation=ISOLATION,
                log=evidence(directory, 'engine.log', m),
                limitation='Virtual capture only. No physical or multiuser certification.')


def verify_receipt(root, request, *, expected_receipt_sha256=None):
    root = Path(root)
    p = plan(request)
    if p['mode'] in WASM_MODES:
        try:
            from lab_wasm_verify import verify_wasm_receipt
        except ImportError as exc:
            raise NotImplementedError('WASM receipt verification unavailable') from exc
        return verify_wasm_receipt(root, p['request'], expected_receipt_sha256=expected_receipt_sha256)
    if expected_receipt_sha256 is not None:
        raise ValueError('external receipt pin is WASM-only')
    if p['mode'] != 'FULL_SYSTEM' or canonical(read_json(root/'request.json')) != canonical(p['request']):
        raise ValueError('unexpected request')
    try:
        result = success(root, p)
    except (wave.Error, EOFError) as exc:
        raise ValueError('invalid audio artifact') from exc
    if canonical(result) != canonical(read_json(root/'receipt.json')):
        raise ValueError('receipt mismatch')
    return result


def dispatch(request, root, engine=None, firmware=None, *, trusted_lab=False, kit=None):
    p = plan(request)
    if p['mode'] in WASM_MODES:
        from lab_wasm import wasm_dispatch
        return wasm_dispatch(p, root, engine, firmware, kit, trusted_lab=trusted_lab is True)
    if kit is not None:
        raise ValueError('native dispatcher does not accept a WASM kit')
    r = p['request']
    result = {k: p[k] for k in ('schema', 'profile', 'mode', 'request_sha256', 'capabilities')}
    result.update(status='NOT_EXECUTED', isolation='NOT_CERTIFIED')
    if p['adapter'] not in ('native-shot', 'native-trace'):
        return dict(result, reason='adapter not implemented')
    if trusted_lab is not True:
        return dict(result, reason='trusted single-user lab approval required')
    if engine is None or firmware is None:
        return dict(result, reason='verified local inputs required')
    root = Path(root).absolute()
    if root.is_symlink():
        raise ValueError('invalid output directory')
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    (root/'request.json').write_bytes(canonical(r)+b'\n')
    receipt = root/'receipt.json'
    try:
        check_inputs(r, engine, firmware)
        native_shot(r, engine, firmware, root/'run')
        check_inputs(r, engine, firmware)
        verified = success(root, p, create=True)
        receipt.write_text(json.dumps(verified, indent=2)+'\n')
        return verify_receipt(root, r)
    except Exception as exc:
        result.update(status='ERROR', reason=type(exc).__name__)
        receipt.write_text(json.dumps(result, indent=2)+'\n')
        return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('request', type=Path)
    cli.add_argument('--root', required=True, type=Path)
    cli.add_argument('--engine', type=Path)
    cli.add_argument('--firmware', type=Path)
    cli.add_argument('--trusted-lab', action='store_true')
    cli.add_argument('--kit', type=Path, help='Exact DJ001 r1 ZIP for HOST_WASM only')
    cli.add_argument('--verify-only', action='store_true', help='Re-read a receipt without executing')
    cli.add_argument('--receipt-sha256', help='Independent receipt pin for WASM --verify-only')
    a = cli.parse_args()
    expected = OK
    try:
        with a.request.open('rb') as f:
            raw = f.read(65537)
        if len(raw) > 65536:
            raise ValueError('request exceeds 64 KiB')
        request = json.loads(raw, object_pairs_hook=unique_pairs)
        if a.verify_only:
            if a.kit is not None or a.engine is not None or a.firmware is not None:
                raise ValueError('verification does not take runtime inputs')
            result = verify_receipt(a.root, request, expected_receipt_sha256=a.receipt_sha256)
            if request['mode'] in WASM_MODES:
                expected = 'RECEIPT_VERIFIED'
        else:
            if a.receipt_sha256 is not None:
                raise ValueError('receipt pin requires --verify-only')
            result = dispatch(request, a.root, a.engine, a.firmware, trusted_lab=a.trusted_lab, kit=a.kit)
    except NotImplementedError as exc:
        result = dict(status='NOT_EXECUTED', profile=request['profile'], reason=str(exc))
    except (ValueError, OSError, KeyError, TypeError, RecursionError) as exc:
        result = dict(status='ERROR', reason=type(exc).__name__)
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == expected else 2


if __name__ == '__main__':
    raise SystemExit(main())

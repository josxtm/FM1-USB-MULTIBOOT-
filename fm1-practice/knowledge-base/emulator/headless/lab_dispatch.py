"""Native and WASM capture dispatcher for trusted single-user lab workers only."""
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path
from lab_contract import plan, unique_pairs, WASM_MODES

CAPS = {'lcd.ppm', 'usb.audio.in.s16le'}
HEADER = b'P6\n240 240\n255\n'


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def note_script(events):
    return ','.join(f"{e['at_ms']}:m{(0x90 if e['type']=='note_on' else 0x80)+e['channel']-1:02x}{e['note']:02x}{e['velocity']:02x}" for e in events)


def native_shot(*args, **kwargs):
    from fm1_lab import shot
    return shot(*args, **kwargs)


def evidence(directory, path, manifest):
    directory, path = Path(directory), Path(path)
    rel = path.relative_to(directory).as_posix()
    if path.resolve() != directory.resolve() / rel or not path.is_file():
        raise ValueError('invalid artifact path')
    item = {'bytes': path.stat().st_size, 'sha256': digest(path)}
    if manifest['files'].get(rel) != item:
        raise ValueError('artifact manifest mismatch')
    return dict(item, path=rel)


def collect(directory, request, keys):
    directory = Path(directory)
    m = json.loads((directory/'manifest.json').read_text())
    usb = 'usb.audio.in.s16le' in request['capabilities']
    expected = dict(mode='FULL_SYSTEM', firmware_sha256=request['subject_sha256'],
                    engine_sha256=request['engine_sha256'], exit=0,
                    duration_ms=request['duration_ms'], usb=usb, keys=keys,
                    usb_events=[], interpreter=False)
    if any(m.get(k) != v for k, v in expected.items()):
        raise ValueError('execution manifest mismatch')
    results = {}
    if 'lcd.ppm' in request['capabilities']:
        path = directory/'work/lcd.ppm'
        item = evidence(directory, path, m)
        raw = path.read_bytes()
        if not raw.startswith(HEADER) or len(raw) != len(HEADER)+240*240*3:
            raise ValueError('invalid LCD capture')
        results['lcd.ppm'] = dict(status='CAPTURE_VERIFIED', artifact=item, width=240, height=240)
    if usb:
        path = directory/'usb.raw'
        item = evidence(directory, path, m)
        log = directory/'engine.log'
        evidence(directory, log, m)
        matches = re.findall(r'usb audio: (\d+) ch at (\d+) Hz, (\d+) samples in (\d+) packets \((\d+) empty, (\d+) of them underruns\)', log.read_text())
        if len(matches) != 1:
            raise ValueError('ambiguous USB format evidence')
        ch, rate, samples, packets, empty, underruns = map(int, matches[0])
        if (ch, rate) != (2, 44100) or samples < 2 or samples % 2 or item['bytes'] != samples*2 or not packets or not 0 <= underruns <= empty <= packets:
            raise ValueError('invalid USB capture')
        results['usb.audio.in.s16le'] = dict(status='CAPTURE_VERIFIED', artifact=item, rate_hz=rate, channels=ch, frames=samples//2, packets=packets, empty=empty, underruns=underruns)
    return results


def dispatch(request, root, engine=None, firmware=None, *, trusted_lab=False, kit=None):
    p = plan(request)
    r = p['request']
    if p['mode'] in WASM_MODES:
        from lab_wasm import wasm_dispatch
        return wasm_dispatch(p, root, engine, firmware, kit, trusted_lab=trusted_lab)
    if kit is not None:
        raise ValueError('native dispatcher does not accept a WASM kit')
    result = {k: p[k] for k in ('schema', 'profile', 'mode', 'request_sha256', 'capabilities')}
    result.update(status='NOT_EXECUTED', isolation='NOT_CERTIFIED', limitation='Capture only; no functional or physical fidelity claim')
    if r['profile'] != 'native-felucca-184' or not set(r['capabilities']) <= CAPS:
        return dict(result, reason='adapter or capability not implemented')
    if not trusted_lab:
        return dict(result, reason='trusted single-user lab approval required')
    if engine is None or firmware is None:
        return dict(result, reason='verified local inputs required')
    root = Path(root).resolve()
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    receipt = root/'receipt.json'
    try:
        inputs = root/'inputs'; inputs.mkdir(mode=0o700)
        for source, target, key, mode in ((engine, inputs/'fm1-live', 'engine_sha256', 0o500), (firmware, inputs/'input.fwsc', 'subject_sha256', 0o400)):
            if digest(source) != r[key]:
                raise ValueError('input digest mismatch')
            shutil.copyfile(source, target); target.chmod(mode)
            if digest(target) != r[key]:
                raise ValueError('input copy mismatch')
        keys = note_script(r['events'])
        directory, rc = native_shot(inputs/'fm1-live', inputs/'input.fwsc', r['subject_sha256'], root/'runs', duration=r['duration_ms'], usb='usb.audio.in.s16le' in r['capabilities'], keys=keys, usb_events=())
        if rc != 0:
            raise RuntimeError('engine did not complete')
        directory = Path(directory).resolve()
        if directory.parent != root/'runs':
            raise ValueError('invalid execution directory')
        results = collect(directory, r, keys)
        if digest(inputs/'fm1-live') != r['engine_sha256'] or digest(inputs/'input.fwsc') != r['subject_sha256']:
            raise ValueError('input changed')
        result.update(status='CAPTURE_VERIFIED', capabilities=results, run_path=directory.relative_to(root).as_posix(), note_transport='emulator scripted MIDI, not USB transport')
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
    cli.add_argument('--kit', type=Path, help='Exact DJ001 r1 ZIP for HOST_WASM only')
    cli.add_argument('--trusted-lab', action='store_true')
    a = cli.parse_args()
    with a.request.open('rb') as f:
        raw = f.read(65537)
    if len(raw) > 65536:
        raise ValueError('request exceeds 64 KiB')
    result = dispatch(json.loads(raw, object_pairs_hook=unique_pairs), a.root, a.engine, a.firmware, trusted_lab=a.trusted_lab, kit=a.kit)
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'CAPTURE_VERIFIED' else 2


if __name__ == '__main__':
    raise SystemExit(main())

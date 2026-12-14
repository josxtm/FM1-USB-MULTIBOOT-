"""Offline consumer verifier for the E06 event-free public LCD export only."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

ENGINE = 'dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
FW = 'fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe'
LIMIT = 1024 * 1024
MEMBERS = {'request.json', 'receipt.json', 'lcd.ppm', 'manifest.json'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def read_zip(raw, names):
    require(0 < len(raw) <= LIMIT, 'archive size')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = z.infolist()
        require(len(entries) == len(names) and set(z.namelist()) == names, 'ZIP member allowlist')
        require(sum(e.file_size for e in entries) <= LIMIT, 'uncompressed size')
        require(all(not e.is_dir() and not e.flag_bits & 1 for e in entries), 'invalid ZIP member')
        return {e.filename: z.read(e) for e in entries}  # read checks CRC, never extracts


def verify(path, *, outer, inner, request, receipt, lcd, run, commit, consumer):
    for pin in (outer, inner, request, receipt, lcd):
        require(re.fullmatch(r'[0-9a-f]{64}', pin), 'external SHA256 pin required')
    require(re.fullmatch(r'[0-9a-f]{40}', commit) and re.fullmatch(r'[0-9]+', run), 'run identity')
    require(consumer in {'screen', 'fwi-001'}, 'consumer')
    with Path(path).open('rb') as f:
        raw = f.read(LIMIT + 1)
    require(sha(raw) == outer, 'outer digest')
    raw = read_zip(raw, {'fm1-public-lcd.zip'})['fm1-public-lcd.zip']
    require(sha(raw) == inner, 'inner digest')
    files = read_zip(raw, MEMBERS)
    pins = {'request.json': request, 'receipt.json': receipt, 'lcd.ppm': lcd}
    for name, pin in pins.items():
        require(sha(files[name]) == pin, 'external member digest: ' + name)
    m, q, r = (json.loads(files[n], object_pairs_hook=unique) for n in ('manifest.json', 'request.json', 'receipt.json'))
    require(m == {'schema': 'fm1.public.lcd.capture/v1', 'classification': 'PUBLIC_EVENT_FREE_LCD_ONLY',
                  'consumer': consumer, 'source_commit': commit, 'run_id': run, 'request_sha256': request,
                  'receipt_sha256': receipt, 'files': {n: {'bytes': len(files[n]), 'sha256': p} for n, p in pins.items()}}, 'export manifest')
    require(q['schema'] == 'fm1.emulator.test/v1' and q['mode'] == 'FULL_SYSTEM' and q['profile'] == 'native-felucca-184'
            and q['engine_sha256'] == ENGINE and q['subject_sha256'] == FW and q['subject_kind'] == 'FWSC'
            and q['events'] == [] and q['capabilities'] == ['lcd.ppm'] and type(q['duration_ms']) is int
            and 100 <= q['duration_ms'] <= 3000, 'request scope')
    require(r['status'] == 'CAPTURE_VERIFIED' and r['request_sha256'] == request and
            all(r[k] == q[k] for k in ('schema', 'profile', 'mode', 'engine_sha256', 'subject_sha256')),
            'receipt identity')
    require(set(r['capabilities']) == {'lcd.ppm'}, 'receipt capabilities')
    cap = r['capabilities']['lcd.ppm']
    require(cap['status'] == 'CAPTURE_VERIFIED' and cap['width'] == cap['height'] == 240
            and cap['artifact'] == {'bytes': 172815, 'sha256': lcd, 'path': 'work/lcd.ppm'}, 'LCD receipt')
    require(len(files['lcd.ppm']) == 172815 and files['lcd.ppm'].startswith(b'P6\n240 240\n255\n'), 'PPM format')
    return {'status': 'PUBLIC_LCD_READBACK_PASS', 'run_id': run, 'source_commit': commit,
            'request_sha256': request, 'receipt_sha256': receipt, 'lcd_sha256': lcd,
            'width': 240, 'height': 240, 'provenance': 'EXTERNAL_PINS_MATCHED_NOT_SIGNED'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive')
    for key in ('outer', 'inner', 'request', 'receipt', 'lcd', 'run', 'commit', 'consumer'):
        parser.add_argument('--' + key, required=True)
    args = vars(parser.parse_args())
    archive = args.pop('archive')
    try:
        print(json.dumps(verify(archive, **args), sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, zipfile.BadZipFile) as exc:
        parser.exit(1, 'READBACK_REJECTED: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()

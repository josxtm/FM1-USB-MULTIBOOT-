"""Cross-check fresh v1 suites against the pinned reports through the public CLI."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from lab_contract import KIT_SHA256, PROFILES, WASM_MODES, canonical, unique_pairs
from verify_dispatch import scenarios

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique_pairs)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, label):
    if not condition:
        raise ValueError(label)


def reread(request, root, pin=None, *, reject=False):
    command = [sys.executable, '-B']
    if sys.flags.optimize:
        command.append('-O')
    command.extend([HERE/'lab_dispatch.py', request, '--root', root, '--verify-only'])
    if pin is not None:
        command.extend(['--receipt-sha256', pin])
    proc = subprocess.run(command, capture_output=True, timeout=30)
    result = json.loads(proc.stdout, object_pairs_hook=unique_pairs)
    require(proc.returncode == (2 if reject else 0), 'unexpected verification exit')
    if reject:
        require(result['status'] == 'ERROR', 'invalid receipt accepted')
    return result


def verify(native, wasm, matrix):
    original = read(HERE/'evidence/EMU-CJ-003/results.json')['dispatch']
    acceptance = read(HERE/'emu-djav-003-evidence.json')['results']
    reference = read(HERE/'emu-djav-004-matrix.json')
    names = {name for name, p in PROFILES.items() if p['mode'] in WASM_MODES}
    require(names == set(acceptance) == set(reference['profiles']), 'WASM catalog mismatch')
    require(read(native/'report.json') == original, 'native report differs')
    native_pins = {}
    for case, request in scenarios():
        run = native/case
        require(canonical(read(run/'request.json')) == canonical(request), case)
        actual = reread(run/'request.json', run)
        require(actual['status'] == 'CAPTURE_VERIFIED' and actual == read(run/'receipt.json'), case)
        native_pins[case] = sha(run/'receipt.json')
    require(native_pins == original['receipt_sha256'], 'native receipt mismatch')

    captured = read(wasm/'acceptance.json')
    matrix_sha = sha(matrix/'verify-matrix.json')
    require(matrix_sha == reference['matrix_source_sha256'], 'WASM matrix differs')
    wasm_pins = {}
    tags = ('idle', 'peer-0', 'peer-1', 'peer-2', 'peer-3', 'held', 'button', 'encoder', 'key')
    for name in sorted(names):
        host = PROFILES[name]['mode'] == 'HOST_WASM'
        expected_tags = (*tags, 'save') if host else tags
        for tag in expected_tags:
            case = name + '-' + tag
            receipt = wasm/case/'receipt.json'
            record = read(receipt)
            require(record['status'] == 'CAPTURE_VERIFIED' and record['profile'] == name, case)
            for key in ('mode', 'engine_sha256', 'subject_sha256'):
                require(record[key] == PROFILES[name][key], case)
            require(record.get('kit_sha256') == (KIT_SHA256 if host else None), case)
            for cap, file in [('lcd.rgb565.native', 'lcd.rgb565le'), ('audio.tap.f32le', 'tap.stereo.f32le')]:
                path = receipt.parent/'artifacts'/file
                artifact = record['capabilities'][cap]['artifact']
                require(artifact == dict(path='artifacts/'+file, bytes=path.stat().st_size, sha256=sha(path)), case)
            wasm_pins[case] = sha(receipt)
        flash = wasm/(name + ('-save' if host else '-idle'))/'receipt.json'
        captured[name]['flash_evidence'] = read(flash)['capabilities']['flash.roundtrip']

        request = matrix/(name+'-request.json')
        run = matrix/(name+'-2')
        expected = reference['profiles'][name]
        pin = expected['receipt_sha256']
        checked = reread(request, run, pin)
        require(checked['status'] == 'RECEIPT_VERIFIED' and checked['profile'] == name and
                checked['receipt_sha256'] == pin and checked['provenance'] == 'PIN_MATCHED_NOT_SIGNED' and
                checked['request_sha256'] == expected['request_sha256'] and checked['artifact_count'] == 2 and
                checked['artifacts']['lcd.rgb565.native']['sha256'] == expected['lcd_sha256'] and
                checked['artifacts']['audio.tap.f32le']['sha256'] == expected['pcm_sha256'], name)
        require(reread(request, run)['provenance'] == 'UNANCHORED_LOCAL_INTEGRITY', name)
        reread(request, run, '0'*64, reject=True)
    require(captured == acceptance, 'WASM acceptance differs')
    reread(matrix/'workbench-v14-request.json', matrix/'tamper-copy',
           reference['profiles']['workbench-v14']['receipt_sha256'], reject=True)
    return dict(status='PASS', native_report_sha256=sha(native/'report.json'),
                native_receipt_sha256=native_pins, wasm_acceptance_sha256=sha(wasm/'acceptance.json'),
                wasm_receipt_sha256=wasm_pins, wasm_matrix_sha256=matrix_sha,
                wasm_verified_receipt_sha256={k: v['receipt_sha256'] for k, v in reference['profiles'].items()},
                invalid_pin='REJECTED', altered_lcd='REJECTED')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('native', 'wasm', 'matrix'):
        cli.add_argument('--'+key, type=Path, required=True)
    print(json.dumps(verify(**vars(cli.parse_args())), indent=2, sort_keys=True))

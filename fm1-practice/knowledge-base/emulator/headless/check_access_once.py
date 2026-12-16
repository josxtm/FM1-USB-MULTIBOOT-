"""Offline checks for OPT-CJ-ACCESS-005. No public calls, engine or grants."""
import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
INVENTORY = 'f7a5f3ada5712587304954dc01d2917a929e4e85812127f9bd6ed0f977fae46c'
VERIFIER = 'be4d3e5e0eb0d61cac51bd668830183ff7acb3566885b064518015f34df9dda5'
# Canonical public proposals FAB-04 and UAL #223 (in published order).
PUBLIC = [
    '5fdec28a30a96e748c4fa0eff786d271634dfdee9510408db6647b1b57fd4c5d',
    '90e327287e276c1002a5324207397e625e5de23be624db1dd48d3fc0365e3904',
    '4c0147bdf457d526079a0f8a97c3f511d082696eff094c5921f2a63cdf4ce122',
    'd315be695bd3b4bfa2b4e2195f8bca90a4a08adad11927d3ad3ffd4ef1f83cf6',
    '53a36823fcc82092ce74bce6505a37b3e8697e66df3ccbeef870c20dcaf3a096',
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def stage(lab):
    manifest = HERE / 'execution-install-manifest.json'
    require(hashlib.sha256(manifest.read_bytes()).hexdigest() == INVENTORY, 'inventory pin')
    require(hashlib.sha256((HERE / 'e05_verify_install.py').read_bytes()).hexdigest() == VERIFIER,
            'verifier pin')
    sys.path.insert(0, str(HERE))
    from e05_verify_install import verify
    lab.mkdir(mode=0o700)
    for name in json.loads(manifest.read_bytes())['files']:
        target = lab / name
        target.write_bytes((HERE / name).read_bytes())
        target.chmod(0o400)
    result = verify(lab, manifest, INVENTORY)
    sys.path.insert(0, str(lab))
    return result


def plans():
    """Only public synthetic examples, never submitted to E03."""
    from lab_contract import MIDI, S16, S24, TAP, example, full_example, plan
    from lab_native import settings
    fel = 'native-felucca-184'
    notes = full_example(fel)['events']
    internal = [{k: v for k, v in e.items() if k != 'transport'} for e in notes]
    rows = []

    def add(case, profile, duration, caps, events):
        r = dict(example(profile), duration_ms=duration, capabilities=caps, events=events)
        p = plan(r)
        require(p['status'] == 'PLANNED_NOT_EXECUTED', 'planner')
        rows.append(dict(case=case, profile=profile, duration_ms=duration, capabilities=caps,
                         events=len(events), usb=settings(r)['usb'], request_sha256=p['request_sha256'],
                         status=p['status']))

    add('FAB-ACCESS-001', fel, 2800, ['lcd.ppm', S16, MIDI], notes)
    for case, duration, profile, audio in (
            ('UAL-B02', 2800, fel, S16), ('UAL-B02', 2800, 'native-pcm24-v15', S24),
            ('AL-Q15', 6840, fel, S16), ('AL-Q15', 6840, 'native-v15', TAP)):
        add(case, profile, duration, [audio], [])
        add(case, profile, duration, [audio] if audio == TAP else [audio, MIDI],
            internal if audio == TAP else notes)
        require(rows[-2]['usb'] == rows[-1]['usb'] == (audio != TAP), 'control pair')
    require([r['request_sha256'] for r in rows[:5]] == PUBLIC, 'public request pin')
    return rows


def smoke(root, lab):
    from execution_admission import Admission, Approval
    from execution_once import work_once
    from execution_queue import PIN, Queue, canonical, sha
    from lab_contract import example, plan

    objects, runs, db = root / 'empty', root / 'runs', root / 'queue.db'
    objects.mkdir(mode=0o700)
    runs.mkdir(mode=0o700)
    now = int(time.time())
    key = ('probe-local', 'offline-check', 1)
    envelope = dict(request_id=key[1], attempt=1, lab_commit=PIN, expires=now + 300,
                    request=dict(example('native-v15'), capabilities=['lcd.ppm'], duration_ms=1750))
    approval = Approval(sha(envelope), now, 'fixture-once')
    grants = {key: approval}
    trail = root / 'fixture.jsonl'

    def record(event):
        with trail.open('ab') as out:
            out.write(canonical(event) + b'\n')
            out.flush()
            os.fsync(out.fileno())

    def lookup(*k):
        if k in grants:
            return grants[k], json.loads(trail.read_bytes().splitlines()[0])

    def open_private():
        queue = Queue(db, plan, {key[0]})
        return queue, Admission(queue, {os.geteuid(): key[0]}, grants, record_admission=record)

    def invoke():
        return work_once(queue, lab, objects, runs, lookup=lookup,
                         host_ready=lambda: not any(objects.iterdir()), audit=record)

    peer, client = socket.socketpair()
    with peer, client:
        queue, admission = open_private()
        try:
            for _ in range(2):
                require(admission.submit(peer, canonical(envelope))['state'] == 'pending', 'submit')
        finally:
            queue.close()
        queue, admission = open_private()
        try:
            require(invoke() == 'blocked', 'empty object store must block')
            require(admission.submit(peer, canonical(envelope))['state'] == 'blocked', 'duplicate')
            require(invoke() is None and not any(runs.iterdir()), 'unexpected execution')
            state = admission.status(peer, key[1], 1)
            require(state == dict(request_id=key[1], attempt=1, state='blocked', receipt_sha256=None),
                    'projection')
            require(queue.db.execute('SELECT COUNT(*) FROM jobs').fetchone()[0] == 1, 'deduplication')
        finally:
            queue.close()
    checks = [e for e in map(json.loads, trail.read_bytes().splitlines()) if e['event'] == 'PREFLIGHT_CHECKED']
    require(len(checks) == 1 and checks[0]['request_sha256'] == sha(envelope['request']), 'audit')
    return dict(case='AF_UNIX_LOCAL_FIXTURE', isolation=checks[0]['isolation'], queue_reopened=True,
                submissions=3, rows=1, worker_state=state['state'], empty_objects=True,
                second_call='idle', receipt=False, run_directories=0)


_VERIFY = """
import os, runpy, sys
sys.path.insert(0, '/code')
from netguard import worker_probe
worker_probe(sys.argv[1])
if not all(os.statvfs(s).f_flag & os.ST_RDONLY for s in ('/code', '/capture')):
    raise ValueError('read-only required')
sys.argv = ['lab_dispatch.py','/capture/request.json','--root','/capture','--verify-only']
runpy.run_path('/code/lab_dispatch.py', run_name='__main__')
"""


def reread(root, lab, capture, request_sha, receipt_sha):
    from execution_once import host_probe
    from execution_worker import digest, read_file, validate_reread
    from lab_contract import plan, unique_pairs
    from lab_native import sandbox
    from netguard import namespace

    require(capture.is_absolute() and not capture.is_symlink() and capture.is_dir(), 'private root')
    def read_pair():
        return read_file(capture / 'request.json', 65536), read_file(capture / 'receipt.json', 1048576)
    raw, receipt = read_pair()
    request = json.loads(raw, object_pairs_hook=unique_pairs)
    require(plan(request)['request_sha256'] == request_sha and digest(receipt) == receipt_sha, 'pin')
    host_probe(lab, request)
    work = root / 'work'
    work.mkdir(mode=0o700)
    cmd = sandbox(work, {'/code': lab, '/capture': capture})
    cmd += ['--', '/usr/bin/python3', '-I', '-B', '-c', _VERIFY, namespace()]
    proc = subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    require(not proc.stderr and read_pair() == (raw, receipt), 'changed evidence')
    require(validate_reread(request, receipt, json.loads(proc.stdout)) == receipt_sha, 'readback')
    return dict(status='HISTORICAL_RECEIPT_RECHECKED', request_sha256=request_sha,
                receipt_sha256=receipt_sha, read_only=True, new_receipts=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', type=Path)
    parser.add_argument('--request-sha256')
    parser.add_argument('--receipt-sha256')
    args = parser.parse_args()
    require(sys.flags.isolated and sys.dont_write_bytecode and os.geteuid() != 0, 'use -I -B as non-root')
    os.umask(0o077)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        lab = root / 'lab'
        result = dict(installation=stage(lab), new_firmware_runs=0, dispatch_authorized=False)
        if args.verify_only is not None:
            result['readback'] = reread(root, lab, args.verify_only, args.request_sha256, args.receipt_sha256)
        else:
            require(not (args.request_sha256 or args.receipt_sha256), 'missing --verify-only')
            result.update(plans=plans(), local=smoke(root, lab))
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()

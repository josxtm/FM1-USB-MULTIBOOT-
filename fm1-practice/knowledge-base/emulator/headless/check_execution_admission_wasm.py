"""One-shot private E03 evidence probe, not the E02 worker or a deployment."""
import argparse
import hashlib
import json
import os
import socket
import tempfile
from pathlib import Path

from execution_admission import Admission, Approval, Denied, parse
from execution_queue import PIN, Queue
from lab_contract import PROFILES, WASM_MODES, plan
from lab_dispatch import dispatch, verify_receipt
from test_wasm_integration import scenario


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def run(profile, engine, kit, firmware, parent):
    with tempfile.TemporaryDirectory(prefix='e03-', dir=parent) as work:
        root = Path(work)
        queue = Queue(root / 'jobs.db', plan, {'screen'})
        peer, client = socket.socketpair()
        with peer, client:
            try:
                request = scenario(profile, [
                    dict(at_ms=2350, type='note_on', channel=1, note=60, velocity=100),
                    dict(at_ms=2700, type='note_off', channel=1, note=60, velocity=0),
                ])
                envelope = dict(request_id='pilot', attempt=1, lab_commit=PIN,
                                expires=100, request=request)
                raw = json.dumps(envelope).encode()
                pin = parse(raw)[1]
                audit = []
                gate = Admission(queue, {os.geteuid(): 'screen'},
                                 {('screen', 'pilot', 1): Approval(pin, 1, 'e03-fixture')},
                                 record_admission=audit.append, clock=lambda: 10)
                modified = dict(envelope, expires=101)
                try:
                    gate.submit(peer, json.dumps(modified).encode())
                except Denied:
                    pass
                else:
                    raise RuntimeError('modified envelope admitted')
                require(queue.claim(now=10) is None, 'an unapproved job was inserted')
                require(gate.submit(peer, raw)['state'] == 'pending', 'not admitted')
                job = queue.claim(now=11)
                require(job is not None, 'admitted request missing')
                queued = json.loads(job['request_json'])
                require(queued == request and len(audit) == 1, 'binding lost')
                dest = root / 'run'
                produced = dispatch(queued, dest, engine, firmware, kit=kit, trusted_lab=True)
                require(produced['status'] == 'CAPTURE_VERIFIED',
                        'existing dispatcher did not produce evidence: ' + produced['status'])
                receipt = hashlib.sha256((dest / 'receipt.json').read_bytes()).hexdigest()
                try:
                    verify_receipt(dest, queued, expected_receipt_sha256='0' * 64)
                except ValueError:
                    pass
                else:
                    raise RuntimeError('wrong receipt pin accepted')
                require(gate.status(peer, 'pilot', 1)['state'] == 'running', 'premature verified')
                checked = verify_receipt(dest, queued, expected_receipt_sha256=receipt)
                require(checked['status'] == 'RECEIPT_VERIFIED'
                        and checked['receipt_sha256'] == receipt, 'reread failed')
                queue.finish(job['token'], 'verified', receipt_sha=receipt)
                view = gate.status(peer, 'pilot', 1)
                require(view == dict(request_id='pilot', attempt=1, state='verified',
                                     receipt_sha256=receipt), 'wrong return receipt')
                require(gate.submit(peer, raw)['state'] == 'verified'
                        and queue.claim(now=12) is None, 'replay created a new claim')
                return dict(profile=profile, mode=checked['mode'], artifacts=checked['artifact_count'],
                            request_sha256=checked['request_sha256'], receipt_sha256=receipt,
                            modified_envelope='REJECTED', wrong_receipt_pin='REJECTED',
                            final_state=view['state'], duplicate='NO_NEW_CLAIM')
            finally:
                queue.close()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('profile', choices=[p for p, s in PROFILES.items() if s['mode'] in WASM_MODES])
    cli.add_argument('--engine', type=Path, required=True)
    cli.add_argument('--kit', type=Path)
    cli.add_argument('--firmware', type=Path)
    cli.add_argument('--private-parent', type=Path, required=True)
    a = cli.parse_args()
    print(json.dumps(run(a.profile, a.engine, a.kit, a.firmware, a.private_parent), sort_keys=True))


if __name__ == '__main__':
    main()

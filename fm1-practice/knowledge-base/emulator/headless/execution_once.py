"""Synchronous operator adapter for a private E01 native queue already admitted by E03.

Trusted local library, not a submission channel. No default authority, background
loop, CLI grant, customer-supplied paths or public exports. See OPT-CJ-ACCESS-005.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from e05_verify_install import verify
from execution_admission import Approval, MAX_APPROVAL_AGE, parse
from execution_queue import ID, PIN, canonical, sha
from execution_worker import LocalRuntime, run_one
from lab_contract import plan
from lab_native import sandbox
from netguard import namespace

MANIFEST = 'f7a5f3ada5712587304954dc01d2917a929e4e85812127f9bd6ed0f977fae46c'
CODE = Path(__file__).resolve().parent

# Run the pinned planner inside the original native sandbox, with no executable
# inputs. Use the same probe and namespace comparison as the native worker.
_PROBE = """
import json, os, sys
sys.path.insert(0, '/code')
from lab_contract import plan
from netguard import worker_probe
probe = worker_probe(sys.argv[1])
probe['network_changed'] = probe.pop('parent') != probe.pop('worker')
probe['readonly'] = all(os.statvfs(s).f_flag & os.ST_RDONLY for s in
                       ('/usr','/code','/inputs/request.json'))
probe['no_devices'] = not any(os.path.exists(s) for s in ('/dev/snd','/dev/bus/usb'))
with open('/inputs/request.json','rb') as f:
    probe['planned'] = plan(json.load(f))['request_sha256']
print(json.dumps(probe))
"""


def host_probe(lab, request):
    """Raise on any mismatch. This is a technical check, never a host approval."""
    planned = plan(request)
    if (planned['mode'] != 'FULL_SYSTEM' or os.geteuid() == 0
            or any(Path(p).exists() for p in ('/dev/snd', '/dev/bus/usb'))):
        raise ValueError('native host required')
    lab = Path(lab)
    manifest = CODE / 'execution-install-manifest.json'
    verify(lab, manifest, MANIFEST)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        work = path / 'work'
        work.mkdir(mode=0o700)
        q = path / 'request.json'
        q.write_bytes(canonical(request))
        cmd = sandbox(work, {'/code':lab, '/inputs/request.json':q})
        cmd += ['--', '/usr/bin/python3', '-I', '-B', '-c', _PROBE, namespace()]
        proc = subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
        observed = json.loads(proc.stdout)
        expected = dict(network_changed=True, interfaces=['lo'], main_routes=0, loopback=True,
                        external_route=False, readonly=True, no_devices=True, planned=planned['request_sha256'])
        if proc.stderr or observed != expected:
            raise ValueError('sandbox probe mismatch')
    verify(lab, manifest, MANIFEST)
    return observed


def _approved(queue, job, request, lookup, clock):
    """Reconstruct the exact E03 envelope. Lookup is a trusted, live private read.

    The lookup returns (current Approval, durable AUTHORIZATION_MATCHED record)
    only for an effective, unrevoked private grant, including retry and return
    scope. Missing grants return None. Never use data supplied by the requester.
    """
    key = job['consumer'], job['request_id'], job['attempt']
    if (key[0] not in queue.allowed or job['lab_commit'] != PIN or not 1 <= key[2] <= 3
            or request['mode'] != 'FULL_SYSTEM' or plan(request)['request_sha256'] != job['request_sha']):
        return False
    envelope, digest = parse(canonical(dict(request_id=key[1], attempt=key[2],
        lab_commit=PIN, expires=job['expires'], request=request)))
    record = lookup(*key)
    if record is None:
        return False
    approval, intent = record
    if (type(approval) is not Approval or type(approval.valid_from) is not int
            or type(approval.audit_id) is not str or not ID.fullmatch(approval.audit_id)
            or approval.envelope_sha256 != digest or type(intent) is not dict
            or type(intent.get('at')) is not int):
        return False
    now, expiry = int(clock()), envelope['expires']
    expected = dict(event='AUTHORIZATION_MATCHED', at=intent['at'], consumer=key[0],
                    request_id=key[1], attempt=key[2], approval_id=approval.audit_id,
                    envelope_sha256=digest, lab_commit=PIN)
    return (0 <= approval.valid_from <= intent['at'] <= now < expiry
            and expiry - approval.valid_from <= MAX_APPROVAL_AGE
            and canonical(intent) == canonical(expected))


def _check_install(lab):
    verify(lab, CODE / 'execution-install-manifest.json', MANIFEST)
    for name in ('execution_admission', 'execution_queue', 'execution_worker',
                 'lab_contract', 'lab_native', 'netguard'):
        if Path(sys.modules[name].__file__).resolve() != Path(lab).resolve() / (name + '.py'):
            raise ValueError('import from verified installation required')


def work_once(queue, lab, objects, runs, *, lookup, host_ready, audit, clock=time.time):
    """Consume at most one FIFO head from the dedicated private native queue.

    Call only inside a supervised, quota-bounded host, after verifying the
    immutable E05 installation. E03 handles submission and status separately.
    The host must provide all three trusted callbacks. An exception after a
    claim deliberately leaves uncertain work running for supervised recovery.
    """
    if not all(callable(f) for f in (lookup, host_ready, audit, clock)):
        raise ValueError('trusted operator callbacks required')
    _check_install(lab)
    claimed = None

    def authorize(job, request):
        nonlocal claimed
        claimed = job
        return _approved(queue, job, request, lookup, clock)

    def preflight(root, pin, request):
        if pin != PIN or host_ready() is not True:
            return False
        isolation = host_probe(root, request)
        audit(dict(event='PREFLIGHT_CHECKED', consumer=claimed['consumer'],
                   request_id=claimed['request_id'], attempt=claimed['attempt'],
                   run_ref=hashlib.sha256(claimed['token'].encode()).hexdigest(),
                   request_sha256=sha(request), isolation=isolation, at=int(clock())))
        # Re-read after the potentially slow host check and durable audit.
        return (host_ready() is True and
                _approved(queue, claimed, request, lookup, clock))

    runtime = LocalRuntime(lab, objects, runs, PIN, None, preflight)
    return run_one(queue, runtime, authorize, clock=clock)

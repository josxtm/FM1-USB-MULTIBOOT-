"""E02 candidate: trusted single-worker adapter. No listener or automatic deployment."""
import hashlib
import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path


class Blocked(Exception):
    pass


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read_file(path, limit):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= limit:
            raise ValueError('invalid file')
        raw = f.read(limit+1)
    if len(raw) != info.st_size:
        raise ValueError('file changed or exceeds limit')
    return raw


def write_once(path, raw):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def validate_capture(request, raw):
    r = json.loads(raw)
    if (r['status'] != 'CAPTURE_VERIFIED' or r['request_sha256'] != digest(canonical(request))
            or any(r[k] != request[k] for k in ('schema','profile','mode','engine_sha256','subject_sha256'))
            or set(r['capabilities']) != set(request['capabilities'])):
        raise ValueError('capture identity mismatch')
    return r


def validate_reread(request, raw, reread):
    r = validate_capture(request, raw)
    if request['mode'] == 'FULL_SYSTEM':
        if reread != r or any(x['status'] != 'CAPTURE_VERIFIED' for x in r['capabilities'].values()):
            raise ValueError('native re-read mismatch')
    elif (reread['status'] != 'RECEIPT_VERIFIED' or reread['receipt_sha256'] != digest(raw)
          or reread['provenance'] != 'PIN_MATCHED_NOT_SIGNED' or any(reread[k] != r[k] for k in ('schema','profile','mode','request_sha256'))):
        raise ValueError('WASM re-read mismatch')
    return digest(raw)


def run_one(queue, runtime, authorize, *, clock=time.time):
    """Authorize again after claim. Uncertain failures remain running for recovery."""
    job = queue.claim(now=int(clock()))
    if job is None:
        return None
    token = job['token']
    try:
        request = json.loads(job['request_json'])
        if digest(canonical(request)) != job['request_sha']:
            raise ValueError('queue identity mismatch')
        if job['expires'] <= int(clock()) or authorize(job, request) is not True:
            raise Blocked('approval expired or revoked')
        result = runtime.execute(job, request)
        if result is None:
            queue.finish(token, 'error')
            return 'error'
        queue.finish(token, 'verified', receipt_sha=result)
        return 'verified'
    except Blocked:
        queue.finish(token, 'blocked')
        return 'blocked'
    # Any unexpected exception, timeout or DB failure deliberately keeps claim.


class LocalRuntime:
    """Only on a provisioned private host, with immutable trusted checkout and inputs.

    Host must provide aggregate quota, process supervision and exclusive control of
    private roots. The caller's preflight is mandatory; no production host installed.
    """
    def __init__(self, lab, objects, runs, pin, kit_sha, preflight):
        self.lab, self.objects, self.runs = map(Path, (lab, objects, runs))
        self.pin, self.kit_sha, self.preflight = pin, kit_sha, preflight

    def input(self, sha):
        if len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha):
            raise Blocked('invalid pin')
        p = self.objects / sha
        try:
            if digest(read_file(p, 64*1024*1024)) != sha or p.stat().st_mode & 0o222:
                raise Blocked('unverified or writable input')
        except (OSError, ValueError):
            raise Blocked('input unavailable') from None
        return p

    def command(self, args, wasm):
        command = [sys.executable, '-I', '-B', '-c',
                   'import runpy,sys; p=sys.argv.pop(1); sys.path.insert(0,p); runpy.run_path(p+"/lab_dispatch.py",run_name="__main__")',
                   str(self.lab), *map(str,args)]
        if wasm:
            command = ['/usr/bin/unshare','-Urn','--',*command]
        # Private spools avoid buffering unbounded stdout/stderr in memory.
        with tempfile.TemporaryFile(dir=self.runs) as stdout_file, tempfile.TemporaryFile(dir=self.runs) as stderr_file:
            proc = subprocess.Popen(command, cwd=self.lab, env={'PATH':'/usr/bin:/bin','LANG':'C','TZ':'UTC'},
                                    stdin=subprocess.DEVNULL, stdout=stdout_file, stderr=stderr_file,
                                    start_new_session=True)
            try:
                proc.wait(timeout=120)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait(timeout=5)
                raise  # supervisor must confirm no descendants before recovery
            stdout_file.seek(0)
            stdout = stdout_file.read(1024*1024+1)
            if len(stdout) > 1024*1024:
                raise ValueError('oversized response')
            return proc.returncode, json.loads(stdout)

    def execute(self, job, request):
        if job['lab_commit'] != self.pin or self.preflight(self.lab, self.pin, request) is not True:
            raise Blocked('host or code preflight not approved')
        engine = self.input(request['engine_sha256'])
        host = request['mode'] == 'HOST_WASM'
        wasm = request['mode'] != 'FULL_SYSTEM'
        extra = ['--kit',self.input(self.kit_sha)] if host else ['--firmware',self.input(request['subject_sha256'])]
        # Random claim token is local only; use hash to select new private run directory.
        base = self.runs / digest(job['token'].encode())
        base.mkdir(mode=0o700, exist_ok=False)
        q = base/'request.json'
        write_once(q, canonical(request))
        root = base/'capture'
        rc, output = self.command([q,'--root',root,'--engine',engine,*extra,'--trusted-lab'],wasm)
        if rc == 2 and output.get('status') == 'NOT_EXECUTED':
            raise Blocked('dispatcher not executed')
        if rc != 0 or output.get('status') != 'CAPTURE_VERIFIED':
            return None
        raw = read_file(root/'receipt.json',1024*1024)
        if validate_capture(request,raw) != output:
            raise ValueError('stdout and receipt differ')
        pin = digest(raw)
        write_once(base/'receipt.sha256',pin.encode()+b'\n')
        args = [q,'--root',root,'--verify-only']
        if wasm:
            args += ['--receipt-sha256',pin]
        rc, reread = self.command(args,wasm)
        if rc != 0 or digest(read_file(root/'receipt.json',1024*1024)) != pin:
            raise ValueError('re-read failed')
        verified = validate_reread(request,raw,reread)
        write_once(base/'verification.json',canonical(reread))
        return verified

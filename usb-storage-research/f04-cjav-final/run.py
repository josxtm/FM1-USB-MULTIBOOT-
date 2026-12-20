"""Supervisor for the pinned, trusted workload only. Run from prepared emu."""
import ctypes as C
import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time
from verify import decode, oracle, sha

sys.path.insert(0, 'ref/f03-r9')
import check
import sandbox
from supervise import pinned

if not __debug__:
    raise RuntimeError('checks require assertions')

D = Path(__file__).resolve().parent
BASE = Path('media/AUD005-A.img').resolve()
M = 1 << 20
E = Path('evidence')
PROFILES = ('OLD-poll','OLD-irq','NEW-poll','NEW-irq')
results = []


def ro():
    disk = pinned('A', BASE.read_bytes())
    meta = json.loads(pinned('fixtures', Path('media/fixtures.json').read_bytes()))[0]
    binary = Path('target/debug/examples/lab').read_bytes()
    print('rebuilt lab', hashlib.sha256(binary).hexdigest())
    for part in ('OLD', 'NEW'):
        profile = json.loads(pinned(part, Path(f'ref/f03-r8/{part}.json').read_bytes()))
        for mode in ('irq', 'poll'):
            pinned(mode, Path(f'crates/fm1-soc/examples/{mode}.bin').read_bytes())
            rc, raw = sandbox.run(binary, [part, mode, 'run'], disk)
            assert rc == 0, raw[-256:]
            result = check.verify(raw, profile, mode, disk, meta['files'])
            assert raw == gzip.decompress(Path(f'ref/f03-r9/logs/{part}-{mode}.trace.gz').read_bytes())
            (E/f'{part}-{mode}.trace.gz').write_bytes(gzip.compress(raw,mtime=0))
            print(part, mode, hashlib.sha256(raw).hexdigest(), result)


def run(state, case, expected=0, profile=0):
    prior = sha(state.read_bytes())
    cpu = 20
    wall = 1 if case == 'wall' else 30

    def limits():
        for key, n in [(resource.RLIMIT_AS, 1024*M), (resource.RLIMIT_CPU, cpu),
                       (resource.RLIMIT_FSIZE, M), (resource.RLIMIT_NOFILE, 64),
                       (resource.RLIMIT_CORE, 0)]:
            resource.setrlimit(key, (n, n))

    cmd = ['bwrap', '--unshare-all', '--as-pid-1', '--new-session', '--die-with-parent',
           '--clearenv', '--cap-drop', 'ALL', '--ro-bind', '/usr', '/usr',
           '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
           '--ro-bind', str(D/'worker.py'), '/test/worker.py',
           '--ro-bind', str(Path('backend').resolve()), '/backend',
           '--ro-bind', str(Path('target/bridge.so').resolve()), '/bridge.so',
           '--ro-bind', str(BASE), '/base', '--setenv', 'PYTHONPATH', '/backend']
    if case == 'enospc':
        cmd += ['--size', '16384', '--tmpfs', '/disk']
    else:
        cmd += ['--bind', str(state), '/disk/state']
    with tempfile.TemporaryFile() as filt, tempfile.TemporaryFile() as trace:
        sandbox.filter_fd(filt)
        cmd += ['--remount-ro', '/', '--seccomp', str(filt.fileno()), '--',
                '/usr/bin/python3', '-B', '/test/worker.py', case, str(profile)]
        start = time.monotonic()
        with subprocess.Popen(cmd, preexec_fn=limits, stdout=trace,
                              stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                              pass_fds=(filt.fileno(),)) as proc:
            try:
                raw, _ = proc.communicate(timeout=wall)
                rc = proc.returncode
            except subprocess.TimeoutExpired:
                proc.kill()
                raw, _ = proc.communicate(timeout=3)
                rc = 'wall'
        trace.seek(0)
        raw = trace.read(M+1)
        assert len(raw) <= M
        if rc != expected:
            print(raw[-1000:], flush=True)
        # No descendants should survive namespace teardown, including on timeout.
        deadline = time.monotonic() + 3
        reaped = []
        while True:
            try:
                pid, status = os.waitpid(-1, os.WNOHANG)
            except ChildProcessError:
                break
            if pid:
                reaped.append(os.waitstatus_to_exitcode(status))
            elif time.monotonic() >= deadline:
                raise RuntimeError('descendant still running')
            else:
                time.sleep(.01)
        if reaped:
            print('adopted exits', reaped, 'tree empty')
            assert rc == 'wall' and all(code == -signal.SIGKILL for code in reaped)
        assert rc == expected, (case, rc, expected)
        assert state.stat().st_size <= M
        assert list(state.parent.iterdir()) == [state]
        assert pinned('A', BASE.read_bytes())
        after = sha(state.read_bytes())
        if case not in ('init','commit','second','limits','before','after','empty'):
            assert after == prior
        elapsed = round(time.monotonic()-start,3)
        file = f'{len(results):02}-{PROFILES[profile]}-{case}.log'
        (E/file).write_bytes(raw)
        decode(raw,profile,reference)
        results.append(dict(file=file,sha256=sha(raw),case=case,profile=PROFILES[profile],
                            seconds=elapsed,status=rc,before=prior,after=after,
                            bytes=state.stat().st_size,tree_empty=True,base_pin=True))
        print(file,rc,elapsed,'s',state.stat().st_size,'B',after,flush=True)
        return raw


def receipt(raw):
    return json.loads(next(l.split(' ',2)[2] for l in raw.decode().splitlines()
                           if l.startswith('DURABLE ')))


def recovered(raw):
    line = next(l for l in raw.decode().splitlines() if l.startswith('RECOVER '))
    return json.loads(line[line.index('{'):])


def exercise():
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/'state'
        f.touch(mode=0o600)
        run(f,'limits')
        assert f.stat().st_size == M
        f.write_bytes(b'')
        run(f,'wall','wall')
        run(f,'init')
        for case in ('ro','invalid','outside','short','before-csw','post-unplug','post-reset',
                     'post-abort','reconnect','wrong-binding','wrong-epoch','wrong-plan','wrong-view'):
            raw = run(f,case,profile=3)
            assert b'DENIED' in raw and b'DURABLE' not in raw
        run(f,'pre-save',70)
        run(f,'empty')
        pristine = f.read_bytes()
        selector = pristine[:4096]
        run(f,'before',71)
        assert f.read_bytes()[:4096] == selector
        assert b'ROLLBACK' in run(f,'empty')
        assert f.read_bytes() == pristine
        run(f,'after',72)
        a = recovered(run(f,'recover'))
        for profile in range(4):
            f.write_bytes(b'')
            run(f,'init',profile=profile)
            r = receipt(run(f,'commit',profile=profile))
            assert {r['tx']:r} == a == recovered(run(f,'recover',profile=profile))
        assert recovered(run(f,'cancel-second',profile=3)) == a
        second = receipt(run(f,'second',profile=3))
        both = recovered(run(f,'both',profile=3))
        assert both == {**a, second['tx']:second}
        b = run(f,'enospc',profile=3)
        assert b'RUST persist offset 4096' in b and b'errno 28' in b and b'RETRY generation=2' in b
        assert recovered(b[b.rindex(b'RECOVER '):]) == both
        # Tamper only disposable copies. Verify rejection without repair.
        good = f.read_bytes()
        for i, err in [(0,b'Invalid: selector'), (4096,b'Invalid: slot')]:
            corrupt = bytearray(good)
            corrupt[i] ^= 128
            f.write_bytes(corrupt)
            assert err in run(f,'recover',1)
        f.write_bytes(b'')
        run(f,'cpu',128+signal.SIGKILL)


if __name__ == '__main__':
    if C.CDLL(None).prctl(36,1,0,0,0):
        raise RuntimeError('subreaper')
    E.mkdir()
    reference = oracle()
    print('Independent expected sectors/WAV/image', [r[1:] for r in reference])
    ro()
    exercise()
    (E/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    print('PASS supervised attempts',len(results),'RO traces',4,'base',sha(BASE.read_bytes()))

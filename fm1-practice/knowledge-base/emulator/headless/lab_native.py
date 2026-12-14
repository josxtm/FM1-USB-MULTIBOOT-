"""Private, bounded native shot. Only pinned FULL_SYSTEM requests enter the sandbox."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from lab_contract import (DESCRIPTOR, HELLO, PANEL, PCM24_ENGINES, S16, S24, TAP,
                          plan, unique_pairs)
from netguard import namespace, worker_probe

QUERIES = {
    DESCRIPTOR: ('f07d464c05001df7', 'f07d464c05001d0d0140404010404c454e0000f7'),
    HELLO: ('f07d465054010102f7', 'f07d465054014102001b0e070154455448455220312e3272f7'),
}
PANEL_SCRIPT = [(1350, '21'), (1550, '21^'), (1650, '7'), (1750, '7^'), (1800, 'e0:1')]


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def check_inputs(r, engine, firmware):
    if digest(engine) != r['engine_sha256'] or digest(firmware) != r['subject_sha256']:
        raise ValueError('input digest mismatch')
    if Path('/dev/snd').exists() or Path('/dev/bus/usb').exists():
        raise RuntimeError('physical devices visible')


def scripts(events, caps):
    keys = list(PANEL_SCRIPT) if PANEL in caps else []
    sends = [(1200, QUERIES[c][0]) for c in caps if c in QUERIES]
    for e in events:
        status = (0x90 if e['type'] == 'note_on' else 0x80) + e['channel'] - 1
        data = bytes([status, e['note'], e['velocity']]).hex()
        if e.get('transport') == 'usb':
            sends.append((e['at_ms'], data))
        else:
            keys.append((e['at_ms'], 'm' + data))
    keys.sort(key=lambda i: i[0])
    sends.sort(key=lambda i: i[0])
    return ','.join(f'{t}:{key}' for t, key in keys), [[t, data] for t, data in sends]


def settings(r):
    caps = r['capabilities']
    keys, sends = scripts(r['events'], caps)
    audio = S16 in caps or S24 in caps
    return dict(mode='FULL_SYSTEM', firmware_sha256=r['subject_sha256'],
                engine_sha256=r['engine_sha256'], exit=0, duration_ms=r['duration_ms'],
                usb=bool(audio or sends or PANEL in caps), keys=keys, usb_events=sends,
                interpreter=False)


def sandbox(work, mounts):
    """Only work is persisted writable. No ambient env, host devices or host network."""
    cmd = ['/usr/bin/bwrap', '--unshare-user', '--unshare-pid', '--unshare-ipc',
           '--unshare-uts', '--unshare-net', '--die-with-parent', '--clearenv',
           '--setenv', 'LANG', 'C', '--ro-bind', '/usr', '/usr',
           '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/lib', '/lib',
           '--symlink', 'usr/lib64', '/lib64', '--dev', '/dev', '--proc', '/proc',
           '--tmpfs', '/tmp', '--bind', str(work), '/work', '--chdir', '/work']
    for target, source in mounts.items():
        cmd.extend(['--ro-bind', str(Path(source).resolve(strict=True)), target])
    return cmd


def native_shot(r, engine, firmware, directory):
    code = Path(__file__).resolve().parent
    mounts = {'/code/' + n: code/n for n in ('lab_contract.py', 'lab_native.py', 'netguard.py')}
    mounts.update({'/inputs/fm1-live': engine, '/inputs/input.fwsc': firmware})
    directory.mkdir(mode=0o700, parents=True)
    cmd = sandbox(directory, mounts) + ['--', '/usr/bin/python3', '-B', '/code/lab_native.py', namespace()]
    with (directory/'worker.log').open('xb') as log:
        subprocess.run(cmd, input=json.dumps(r).encode(), stdout=log, stderr=subprocess.STDOUT,
                       timeout=45, check=True)


def worker(parent):
    planned = plan(json.load(sys.stdin, object_pairs_hook=unique_pairs))
    r = planned['request']
    if r['mode'] != 'FULL_SYSTEM':
        raise ValueError('not a native profile')
    engine, fw = '/inputs/fm1-live', '/inputs/input.fwsc'
    check_inputs(r, engine, fw)
    if not all(os.statvfs(p).f_flag & os.ST_RDONLY for p in (engine, fw, __file__)):
        raise RuntimeError('expected read-only inputs')
    probe = worker_probe(parent)
    m = settings(r)
    m['request_sha256'] = planned['request_sha256']
    caps = r['capabilities']
    env = {'PATH': '/usr/bin:/bin', 'LANG': 'C', 'HOME': '/nonexistent',
           'FM1_BENCH_KEYS': m['keys']}
    cmd = ['/usr/bin/prlimit', '--as=1073741824', '--cpu=40', '--fsize=67108864',
           '--nofile=128', '--core=0', '--', engine, '--fwsc', fw, '--shot',
           str(r['duration_ms']), '--lcd-only', '--midi', 'none']
    if TAP in caps:
        cmd.extend(['--record', 'frames'])
    if m['usb']:
        cmd.append('--usb')
        env.update(FM1_USB_TRACE='1', FM1_USB_SEND=';'.join(f'{t}:{d}' for t, d in m['usb_events']))
    if S16 in caps or S24 in caps:
        env.update(FM1_USB_WAV='usb.raw', FM1_USB_RATE='44100')
        if r['engine_sha256'] in PCM24_ENGINES:
            env['FM1_USB_PCM_TRACE'] = '1'
    Path('work').mkdir()
    with Path('engine.log').open('xb') as log:
        subprocess.run(cmd, stdin=subprocess.DEVNULL, env=env, stdout=log, stderr=subprocess.STDOUT,
                       timeout=30, check=True)
    check_inputs(r, engine, fw)
    m['isolation'] = dict(readonly_inputs=True, network_changed=probe['worker'] != parent,
                          loopback=probe['loopback'], interfaces=probe['interfaces'],
                          main_routes=probe['main_routes'], external_route=probe['external_route'])
    m['files'] = {str(p): dict(bytes=p.stat().st_size, sha256=digest(p))
                  for p in Path('.').rglob('*') if p.is_file() and p.name != 'worker.log'}
    Path('manifest.json').write_text(json.dumps(m, indent=2) + '\n')


if __name__ == '__main__':
    worker(sys.argv[1])

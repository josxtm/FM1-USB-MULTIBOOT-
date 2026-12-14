"""Four simultaneous official RPC sessions. Adapted from EMU-DJOS-002 (3b000b3)."""
import argparse
import errno
import json
import os
import socket
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path

from lab_contract import FELUCCA, NATIVE
from lab_native import digest, sandbox
from netguard import namespace, worker_probe


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def publish(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data))
    tmp.replace(path)


def wait(path):
    until = time.monotonic() + 20
    while not path.exists():
        if time.monotonic() > until:
            raise TimeoutError(path.name)
        time.sleep(0.03)
    return json.loads(path.read_text())


def worker(args):
    from fm1_lab import Session
    probe = worker_probe(args.worker)
    work = Path('/work')
    require((work/'marker').read_text() == str(args.index), 'wrong workspace')
    for path in args.deny:
        require(not Path(path).exists(), 'foreign path visible')
    engine, fw = Path('/input/fm1-live'), Path('/input/input.fwsc')
    for path in (fw, engine, Path(__file__)):
        require(os.statvfs(path).f_flag & os.ST_RDONLY, 'writable mount')
    with Session(engine, fw, FELUCCA, work/'sessions') as session:
        start = time.monotonic_ns()
        time.sleep(2)
        require(not session.call('getInfo')['halted'], 'halted')
        before = session.call('lcdHash')['hash']
        port = session.ws.sock.getpeername()[1]
        publish(work/'ready', [port, probe['worker']])
        peers = wait(work/'peers')
        require(len(set(peers)) == 3 and port not in peers, 'ambiguous peer ports')
        for other in peers:
            with socket.socket() as sock:
                sock.settimeout(1)
                require(sock.connect_ex(('127.0.0.1', other)) == errno.ECONNREFUSED, 'peer RPC reachable')
        publish(work/'checked', True)
        wait(work/'go')
        if args.index == args.treatment:
            session.call('pressButton', id=7, ms=100)
        time.sleep(0.8)
        after = session.call('lcdHash')['hash']
        end = time.monotonic_ns()
    rec = json.loads((session.directory/'rpc.json').read_text())
    require(rec['graceful'] and rec['exit'] == 0, 'RPC shutdown')
    publish(work/'result', dict(before=before, after=after, start=start, end=end,
                               exit=rec['exit'], denied_paths=len(args.deny),
                               readonly_mounts=3, rpc_refused=len(peers)))


def cohort(args):
    root = args.root.resolve()
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    code = Path(__file__).resolve().parent
    files = ['verify_isolation.py', 'fm1_lab.py', 'lab_native.py', 'lab_contract.py', 'netguard.py']
    mounts = {'/code/'+name: code/name for name in files}
    mounts.update({'/deps/websocket': args.deps/'websocket',
                   '/input/input.fwsc': args.firmware, '/input/fm1-live': args.engine})
    require(digest(args.engine) == NATIVE and digest(args.firmware) == FELUCCA, 'wrong inputs')
    dirs = [root/str(i) for i in range(4)]
    for i, d in enumerate(dirs):
        d.mkdir()
        (d/'marker').write_text(str(i))
    with ExitStack() as stack:
        jobs = []
        for i, d in enumerate(dirs):
            deny = [str(x/'marker') for x in dirs if x != d]
            deny.extend([str(args.engine.resolve()), str(args.firmware.resolve())])
            cmd = sandbox(d, mounts) + [
                '--setenv', 'PYTHONPATH', '/deps', '--', '/usr/bin/python3', '-B',
                '/code/verify_isolation.py', '--worker', namespace(), '--index', str(i),
                '--treatment', str(args.treatment), '--deny', *deny]
            log = stack.enter_context((d/'worker.log').open('xb'))
            job = stack.enter_context(subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                                                       stdout=log, stderr=subprocess.STDOUT))
            stack.callback(job.kill)
            jobs.append(job)
        ready = [wait(d/'ready') for d in dirs]
        require(len({net for _, net in ready}) == 4, 'shared net namespace')
        for i, d in enumerate(dirs):
            publish(d/'peers', [port for j, (port, _) in enumerate(ready) if j != i])
        require(all(wait(d/'checked') for d in dirs), 'peer probes incomplete')
        for d in dirs:
            publish(d/'go', True)
        require(all(job.wait(timeout=12) == 0 for job in jobs), 'worker failed')
    results = [wait(d/'result') for d in dirs]
    flashes = [next((d/'sessions').glob('*/flash.bin')).stat() for d in dirs]
    require(len({(s.st_dev, s.st_ino) for s in flashes}) == 4 and
            all(s.st_size == 1048576 for s in flashes), 'flash isolation')
    require(digest(args.engine) == NATIVE and digest(args.firmware) == FELUCCA, 'input changed')
    overlap = min(r.pop('end') for r in results) - max(r.pop('start') for r in results)
    require(overlap > 0 and len({r['before'] for r in results}) == 1, 'overlap or LCD baseline')
    require([i for i, r in enumerate(results) if r['before'] != r['after']] == [args.treatment],
            'unexpected LCD response')
    return dict(status='PASS', treatment=args.treatment, instances=results, network_namespaces=4,
                flash_inodes=4, overlap_ms=round(overlap/1e6, 3), inputs_intact=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'engine', 'firmware', 'deps'):
        cli.add_argument('--'+name, type=Path)
    cli.add_argument('--treatment', type=int, choices=range(4), default=2)
    cli.add_argument('--worker', help=argparse.SUPPRESS)
    cli.add_argument('--index', type=int, help=argparse.SUPPRESS)
    cli.add_argument('--deny', nargs='+', help=argparse.SUPPRESS)
    args = cli.parse_args()
    if args.worker:
        worker(args)
    elif not all((args.root, args.engine, args.firmware, args.deps)):
        cli.error('root, engine, firmware and deps required')
    else:
        report = cohort(args)
        publish(args.root/'aggregate.json', report)
        print(json.dumps(report, indent=2))

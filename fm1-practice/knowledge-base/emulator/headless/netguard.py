"""Private network namespace for the pinned FM1 cold start (Linux only).

Network isolation only: not a filesystem, syscall or multiuser sandbox.
Acquire inputs before invoking this wrapper; no online download in the worker.
"""
import argparse
import json
import os
import signal
import socket
import subprocess
import sys
from pathlib import Path


UNSHARE = '/usr/bin/unshare'
IP = '/usr/sbin/ip'


def namespace():
    return os.readlink('/proc/self/ns/net')


def worker_probe(parent):
    current = namespace()
    if current == parent:
        raise RuntimeError('network namespace did not change')
    # Bubblewrap provisions loopback before dropping privileges. Do not request
    # CAP_NET_ADMIN in a running worker when the interface is already up.
    links = json.loads(subprocess.check_output([IP, '-j', 'link', 'show', 'dev', 'lo'], timeout=5))
    if len(links) != 1 or links[0].get('ifname') != 'lo' or 'UP' not in links[0].get('flags', []):
        raise RuntimeError('loopback not provisioned by sandbox')
    interfaces = sorted(name for _, name in socket.if_nameindex())
    if interfaces != ['lo']:
        raise RuntimeError('unexpected network interface')
    for family in ('-4', '-6'):
        routes = subprocess.check_output([IP, family, '-j', 'route', 'show', 'table', 'main'], timeout=5)
        if json.loads(routes):
            raise RuntimeError('unexpected network route')
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        listener.listen(1)
        with socket.create_connection(listener.getsockname(), timeout=2) as client:
            with listener.accept()[0] as peer:
                client.sendall(b'FM1')
                if peer.recv(3) != b'FM1':
                    raise RuntimeError('loopback transport failed')
    for family, address in ((socket.AF_INET, ('192.0.2.1', 9)),
                            (socket.AF_INET6, ('2001:db8::1', 9, 0, 0))):
        with socket.socket(family, socket.SOCK_DGRAM) as client:
            try:
                client.connect(address)
            except OSError:
                pass
            else:
                raise RuntimeError('unexpected non-loopback connectivity')
    return {'parent': parent, 'worker': current, 'interfaces': interfaces,
            'main_routes': 0, 'loopback': True, 'external_route': False}


def run_isolated(args, timeout=90):
    parent = namespace()
    command = [UNSHARE, '--user', '--map-root-user', '--net', '--',
               sys.executable, str(Path(__file__).resolve()), '--worker', parent, *args]
    process = subprocess.Popen(command, start_new_session=True, close_fds=True,
                               stdin=subprocess.DEVNULL)
    try:
        return process.wait(timeout=timeout)
    except BaseException:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--probe', action='store_true')
    p.add_argument('--root', type=Path)
    p.add_argument('--archive', type=Path)
    p.add_argument('--firmware', type=Path)
    p.add_argument('--worker', help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.probe:
        if any((a.root, a.archive, a.firmware)):
            p.error('probe must not include firmware inputs')
        args = ['--probe']
    else:
        if not all((a.root, a.archive, a.firmware)):
            p.error('offline cold start requires root, archive and firmware')
        args = ['--root', str(a.root.resolve()), '--archive', str(a.archive.resolve()),
                '--firmware', str(a.firmware.resolve())]
    if a.worker is None:
        return run_isolated(args)
    report = worker_probe(a.worker)
    print(json.dumps(report, sort_keys=True), flush=True)
    if not a.probe:
        from coldstart import coldstart
        print(json.dumps(coldstart(a.root, a.archive, a.firmware, online=False), indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

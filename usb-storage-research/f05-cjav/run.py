"""Private F05 supervisor and acceptance suite. No hardware entry points."""
import argparse
import ctypes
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

HERE = Path(__file__).resolve().parent
F04 = HERE.parent / 'f04-cjav-final'
CAP = 1 << 20
BASE_SHA = '830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707'
MANIFEST_SHA = 'beb365d1ed1de7b51e43b32076e42a1c0ec650819aa709e58aac6f6290e9446f'
RECOVERY = ('READ10 d6532ee8995fc97f68ccd6335a8ef95c666591da36ac3aff13fbc4f82c56d498 '
            'FAT 3da54a0214cc5f5deadc0165428b094f2dec845685b1dd6099cc3bd760b669ab '
            'VIEW ef864c57f5c554501193a74a78a62c18e1b7d39c1db089ac3e1ab27f5fd017a9')
PROFILES = {
    'OLD': ('856014', '84030cd4d7d0a256a783b56b72ea8e11b0f5f01fa23423027c51442c29485c45'),
    'NEW': ('B36014', 'b945f3fe385a3eed733732d487c33fc297b3c85100024e2f06aafcc1cee24aca'),
}


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':')).encode('ascii')


def file_sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


class Lab:
    def __init__(self, build, work, evidence):
        self.build, self.work, self.evidence = build, work, evidence
        self.base = build / 'media/AUD005-A.img'
        self.results = []
        check(file_sha(self.base) == BASE_SHA, 'base AUD-005 A')
        check(file_sha(F04 / 'SHA256SUMS') == MANIFEST_SHA, 'F04 manifest')
        subprocess.run(['sha256sum', '-c', '--quiet', 'SHA256SUMS'], cwd=F04, check=True)
        reference = build / 'ref/f03-r9'
        sys.path.insert(0, str(reference))
        from sandbox import filter_fd
        self.filter_fd = filter_fd
        check(ctypes.CDLL(None).prctl(36, 1, 0, 0, 0) == 0, 'subreaper')
        self.probes = {}
        for profile, (jedec, pin) in PROFILES.items():
            raw = (build / 'ref/f03-r8' / (profile + '.json')).read_bytes()
            check(sha(raw) == pin, 'F03 profile')
            config = json.loads(raw)
            check((config['part'], config['jedec'], config['nor'], config['scope'])
                  == (profile, jedec, CAP, 'SYNTHETIC_ONLY'), 'F03 profile fields')
            self.probes[profile] = dict(profile=config['part'], jedec=config['jedec'],
                                        nor_bytes=config['nor'], scope=config['scope'],
                                        configuration_sha256=pin)
        receipts = []
        for logfile in ('23-OLD-poll-commit.log', '32-NEW-irq-commit.log'):
            line = next(s for s in (F04 / 'evidence' / logfile).read_text().splitlines()
                        if s.startswith('DURABLE '))
            receipts.append(json.loads(line.split(' ', 2)[2]))
        check(receipts[0] == receipts[1], 'F04 receipt equivalence')
        self.reference_receipt = receipts[0]

    def manifest(self, part, action, payload):
        receipt = self.reference_receipt
        return dict(schema='fm1.f05.request/v1', operation=action, identity=self.probes[part],
                    media=dict(bytes=34603008, sector_bytes=512, sectors=67584, root_lba=1072,
                               format='FAT32_SUPERFLOPPY', sha256=BASE_SHA),
                    generation=receipt['generation'], transaction=receipt['tx'],
                    plan_sha256=receipt['plan'], view_sha256=receipt['view'], input_sha256=sha(payload))

    def case(self, name, action, *, part='OLD', probe=None, request=None, pin=None,
             payload=b'', target=b'', base=None, reason=None, limit=None):
        directory = self.work / name
        directory.mkdir(mode=0o700)
        files = {key: directory / key for key in ('state', 'input', 'probe', 'request')}
        with files['state'].open('xb') as f:
            f.write(target)
        destination = files['state'].stat()
        if request is None:
            request = self.manifest(part, action, payload)
        if isinstance(request, dict):
            request = encode({'target': [destination.st_dev, destination.st_ino], **request})
        for filename, data in (('input', payload), ('probe', encode(self.probes[part] if probe is None else probe)),
                               ('request', request)):
            with files[filename].open('xb') as f:
                f.write(data)
        base = self.base if base is None else base
        prior_base = file_sha(base)
        cpu, wall = (1, 5) if limit == 'cpu' else (20, 1 if limit == 'wall' else 30)

        def limits():
            for kind, value in ((resource.RLIMIT_AS, 1024 * CAP), (resource.RLIMIT_CPU, cpu),
                                (resource.RLIMIT_FSIZE, CAP), (resource.RLIMIT_NOFILE, 64),
                                (resource.RLIMIT_CORE, 0)):
                resource.setrlimit(kind, (value, value))

        cmd = ['bwrap', '--unshare-all', '--as-pid-1', '--new-session', '--die-with-parent',
               '--clearenv', '--cap-drop', 'ALL', '--chdir', '/',
               '--ro-bind', '/usr', '/usr', '--symlink', 'usr/lib', '/lib',
               '--symlink', 'usr/lib64', '/lib64',
               '--ro-bind', str(F04 / 'worker.py'), '/f04/worker.py',
               '--ro-bind', str(HERE / 'gate.py'), '/f05/gate.py',
               '--ro-bind', str(self.build / 'backend'), '/backend',
               '--ro-bind', str(self.build / 'target/bridge.so'), '/bridge.so',
               '--ro-bind', str(base), '/base',
               '--setenv', 'PYTHONPATH', '/backend:/f04']
        for key in ('probe', 'request', 'input'):
            cmd.extend(('--ro-bind', str(files[key]), '/' + key))
        cmd.extend(('--bind', str(files['state']), '/disk/state'))
        start = time.monotonic()
        # Directory is private and new. Trace and BPF are unnamed host-owned files.
        with tempfile.TemporaryFile(dir=directory) as trace, tempfile.TemporaryFile(dir=directory) as filt:
            self.filter_fd(filt)
            cmd.extend(('--remount-ro', '/', '--seccomp', str(filt.fileno()), '--',
                        '/usr/bin/python3', '-B', '/f05/gate.py', action,
                        sha(request) if pin is None else pin))
            with subprocess.Popen(cmd, preexec_fn=limits, stdout=trace, stderr=subprocess.STDOUT,
                                  stdin=subprocess.DEVNULL, env={'PATH': '/usr/bin:/bin'},
                                  pass_fds=(filt.fileno(),)) as proc:
                try:
                    code = proc.wait(timeout=wall)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=3)
                    code = 'WALL_STOP'
            deadline = time.monotonic() + 3
            while True:
                try:
                    pid, _ = os.waitpid(-1, os.WNOHANG)
                except ChildProcessError:
                    break
                check(time.monotonic() < deadline, 'residual process')
                if not pid:
                    time.sleep(0.01)
            trace.seek(0)
            raw = trace.read(CAP + 1)
        log = raw.decode('utf-8', 'replace')
        (self.evidence / (name + '.log')).write_bytes(raw)
        output = files['state'].read_bytes()
        check(len(output) <= CAP and len(raw) <= CAP, f'{name}: output limit')
        check(file_sha(self.base) == BASE_SHA and file_sha(base) == prior_base, f'{name}: original changed')
        check(files['input'].read_bytes() == payload and files['request'].read_bytes() == request,
              f'{name}: RO inputs changed')
        check(set(directory.iterdir()) == set(files.values()), f'{name}: unexpected file')
        expected_code = {'wall': 'WALL_STOP', 'cpu': 128 + signal.SIGKILL}.get(limit, 2 if reason else 0)
        check(code == expected_code, f'{name}: expected {expected_code}, got {code}\n{log[-1800:]}')
        if reason:
            check(log.strip() == f'DENIED {reason}' and output == target, f'{name}: denial changed state')
        elif action == 'preflight':
            check('ISOLATION verified' in log and len(output) == CAP, 'preflight missing')
        elif limit:
            check(output == target, f'{name}: timeout changed target')
        else:
            check(f'VERIFIED {part} {action}' in log and f'BOOT {part} RDID={PROFILES[part][0]}' in log,
                  f'{name}: missing native witness')
            check(b'ADMITTED' in raw and 'READ10' in log and output != target, f'{name}: incomplete')
            if action == 'commit':
                receipt = next(line for line in log.splitlines() if line.startswith('DURABLE '))
                check(json.loads(receipt.split(' ', 2)[2]) == self.reference_receipt, f'{name}: receipt')
            if action == 'restore':
                check(RECOVERY in log and 'RECOVER 1 duplicates rejected' in log, f'{name}: recovery')
        row = dict(case=name, action=action, requested_profile=part, result='PASS', code=code,
                   denial=reason, target_before=sha(target), target_after=sha(output),
                   input_sha256=sha(payload), request_sha256=sha(request), base_sha256=prior_base,
                   original_unchanged=True, worker_tree_empty=True, output_bytes=len(output),
                   log_sha256=sha(raw), seconds=round(time.monotonic() - start, 3))
        self.results.append(row)
        print(f'{name} PASS {code}' + (f' {reason}' if reason else ''), flush=True)
        return output

    def execute(self):
        self.case('00-isolation', 'preflight')
        self.case('01-cpu-limit', 'cpu', limit='cpu')
        self.case('02-wall-limit', 'wall', limit='wall')
        bundles = {}
        for part in ('OLD', 'NEW'):
            state = self.case(part + '-commit', 'commit', part=part)
            backup = self.case(part + '-backup', 'backup', part=part, payload=state)
            restored = self.case(part + '-restore', 'restore', part=part, payload=backup)
            check(state == restored, part + ': full sidecar byte comparison')
            bundles[part] = (state, backup)
        for part, opposite in (('OLD', 'NEW'), ('NEW', 'OLD')):
            self.case(part + '-cross-profile', 'commit', part=part, probe=self.probes[opposite],
                      reason='profile-mismatch')
            self.case(part + '-cross-backup', 'restore', part=part, payload=bundles[opposite][1],
                      reason='backup-profile')

        old = self.probes['OLD']
        for name, probe in {
            'unknown-jedec': dict(old, jedec='FFFFFF'),
            'contradictory-jedec': dict(old, jedec=PROFILES['NEW'][0]),
            'identity-incomplete': {'profile': 'OLD'},
            'nor-capacity-contradiction': dict(old, nor_bytes=2 * CAP),
            'configuration-altered': dict(old, configuration_sha256='0' * 64),
        }.items():
            self.case(name, 'commit', probe=probe, reason='identity-unknown')
        self.case('unknown-backup', 'backup', probe={}, payload=bundles['OLD'][0], reason='identity-unknown')
        self.case('unknown-restore', 'restore', probe={}, payload=bundles['OLD'][1], reason='identity-unknown')
        self.case('request-sha-mismatch', 'commit', pin='0' * 64, reason='authorization-sha256')
        for name, raw in (('manifest-corrupt', b'{'), ('manifest-duplicate-key', b'{"a":1,"a":2}')):
            self.case(name, 'commit', request=raw, reason='request-manifest')
        request = self.manifest('OLD', 'commit', b'')
        request['plan_sha256'] = '0' * 64
        self.case('plan-incompatible', 'commit', request=request, reason='request-incompatible')

        base_data = self.base.read_bytes()
        for name, data, reason in (
            ('media-short', base_data[:-512], 'media-capacity'),
            ('media-bpb-changed', base_data[:11] + b'\x01' + base_data[12:], 'media-geometry'),
            ('media-byte-changed', base_data[:-1] + bytes([base_data[-1] ^ 1]), 'media-sha256'),
        ):
            fixture = self.work / (name + '.img')
            with fixture.open('xb') as stream:
                stream.write(data)
            self.case(name, 'commit', base=fixture, reason=reason)
        state, backup = bundles['OLD']
        self.case('backup-state-tampered', 'backup', payload=state[:-1] + bytes([state[-1] ^ 1]),
                  reason='state-seal')
        self.case('backup-content-tampered', 'restore', payload=backup[:-1] + bytes([backup[-1] ^ 1]),
                  reason='backup-integrity')
        self.case('backup-header-tampered', 'restore', payload=backup[:12] + b'!' + backup[13:],
                  reason='backup-manifest')
        self.case('restore-without-approval', 'restore', payload=backup, pin='',
                  reason='authorization-sha256')
        self.case('restore-with-write-approval', 'restore', payload=backup,
                  request=self.manifest('OLD', 'commit', backup), reason='request-incompatible')
        request = self.manifest('OLD', 'restore', backup)
        request['target'] = [0, 0]
        self.case('restore-wrong-target', 'restore', payload=backup, request=request, reason='target-identity')
        self.case('restore-target-populated', 'restore', payload=backup, target=state,
                  reason='target-not-empty')
        self.evidence.joinpath('results.json').write_text(
            json.dumps(self.results, sort_keys=True, indent=2) + '\n', encoding='utf-8')
        print(f'{len(self.results)}/{len(self.results)} PASS, original={file_sha(self.base)}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('build', 'work', 'evidence'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    check(sys.platform == 'linux' and os.geteuid() != 0 and __debug__, 'Linux non-root, assertions on')
    os.umask(0o077)
    build, work, evidence = (p.resolve() for p in (args.build, args.work, args.evidence))
    work.mkdir(mode=0o700)
    evidence.mkdir(mode=0o700)
    Lab(build, work, evidence).execute()

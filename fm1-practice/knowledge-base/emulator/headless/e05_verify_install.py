"""E05 offline code inventory verification. Never installs or executes firmware."""
import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path

MAX_FILE = 2 * 1024 * 1024
HEX = re.compile(r'[0-9a-f]{64}')
NAME = re.compile(r'[a-zA-Z0-9_.-]+')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_regular(path, maximum):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as f:
        st = os.fstat(f.fileno())
        require(stat.S_ISREG(st.st_mode) and 0 < st.st_size <= maximum, 'invalid file')
        raw = f.read(maximum + 1)
        require(len(raw) == st.st_size, 'size mismatch')
        return raw


def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, 'duplicate manifest key')
        out[key] = value
    return out


def verify(root, manifest, expected_sha):
    require(isinstance(expected_sha, str) and HEX.fullmatch(expected_sha), 'external manifest pin required')
    raw = read_regular(manifest, MAX_FILE)
    require(hashlib.sha256(raw).hexdigest() == expected_sha, 'manifest pin mismatch')
    doc = json.loads(raw, object_pairs_hook=unique)
    require(type(doc) is dict and set(doc) == {'schema','source_commit','files'}, 'manifest schema')
    require(doc['schema'] == 'fm1.execution.install/v1' and isinstance(doc['source_commit'], str)
            and re.fullmatch(r'[0-9a-f]{40}', doc['source_commit']), 'manifest identity')
    files = doc['files']
    require(type(files) is dict and 0 < len(files) <= 128, 'manifest inventory')
    for name, info in files.items():
        require(NAME.fullmatch(name) and name not in {'.','..'} and not name.startswith('.'), 'invalid member name')
        require(type(info) is dict and set(info) == {'bytes','sha256'} and type(info['bytes']) is int
                and 0 < info['bytes'] <= MAX_FILE and isinstance(info['sha256'],str)
                and HEX.fullmatch(info['sha256']), 'invalid member identity')
    root = Path(root)
    require(root.is_dir() and not root.is_symlink(), 'invalid root')
    require({p.name for p in root.iterdir()} == set(files), 'missing or unexpected member')
    for name, info in sorted(files.items()):
        data = read_regular(root/name, MAX_FILE)
        require(len(data) == info['bytes'] and hashlib.sha256(data).hexdigest() == info['sha256'], 'member mismatch: '+name)
    return {'status':'PASS_INSTALL_INVENTORY','source_commit':doc['source_commit'],'verified_files':len(files),
            'host_certified':False,'firmware_executed':False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path); p.add_argument('manifest',type=Path); p.add_argument('--manifest-sha256',required=True)
    a = p.parse_args()
    try:
        result = verify(a.root,a.manifest,a.manifest_sha256)
    except (OSError,ValueError,TypeError,KeyError):
        print(json.dumps({'status':'REJECTED','host_certified':False,'firmware_executed':False})); return 2
    print(json.dumps(result,sort_keys=True)); return 0

if __name__ == '__main__':
    raise SystemExit(main())

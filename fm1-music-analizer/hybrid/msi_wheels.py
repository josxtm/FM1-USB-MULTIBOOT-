"""Audit a CPython 3.12 Windows wheelhouse without importing its binaries."""
import argparse
import email
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
TORCH = {'cpu': '4027d982eb2781c93825ab9527f17fbbb12dbabf422298e4b954be60016f87d8',
         'cu124': '3313061c1fec4c7310cf47944e84513dcd27b6173b72a349bb7ca68d0ee6e9c0'}


def audit(folder, profile):
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name, parse_wheel_filename
    from packaging.tags import cpython_tags, compatible_tags

    target = dict(sys_platform='win32', os_name='nt', platform_system='Windows',
                  platform_machine='AMD64', python_version='3.12', extra='')
    tags = set(cpython_tags((3, 12), platforms=['win_amd64']))
    tags.update(compatible_tags((3, 12), 'cp312', ['win_amd64']))
    pins = ['decorator==5.3.2', 'colorama==0.4.6', 'pywin32==311', 'torch==2.6.0+' + profile]
    for part in ('dettato', 'qa'):
        pins.extend((ROOT / f'requirements-{part}-lock.txt').read_text().splitlines())
    needed = [Requirement(p) for p in pins if p and not p.startswith('#')]
    records = {}
    for path in sorted(folder.glob('*.whl')):
        name, version, _, platforms = parse_wheel_filename(path.name)
        if name == 'torch' and version.local != profile:
            continue
        if not platforms & tags or name in records:
            raise ValueError(path.name)
        with path.open('rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
        if name == 'torch' and digest != TORCH[profile]:
            raise ValueError('torch checksum')
        with zipfile.ZipFile(path) as z:
            meta = email.message_from_bytes(z.read(next(n for n in z.namelist() if n.endswith('.dist-info/METADATA'))))
            notices = [n for n in z.namelist() if 'license' in n.lower() or 'notice' in n.lower()]
        if canonicalize_name(meta['Name']) != name or meta['Version'] != str(version):
            raise ValueError('metadata ' + name)
        needed.extend(Requirement(r) for r in meta.get_all('Requires-Dist', []))
        license_id = meta['License-Expression'] or meta['License'] or ', '.join(
            c for c in meta.get_all('Classifier', []) if c.startswith('License'))
        if name in ('numpy', 'scipy'):
            license_id = 'BSD-3-Clause + bundled components (see METADATA and notices)'
        if not license_id:
            raise ValueError('missing license ' + name)
        records[name] = dict(version=str(version), file=path.name, sha256=digest,
                             license=license_id, notices=notices, bytes=path.stat().st_size)
    for req in needed:
        if req.marker and not req.marker.evaluate(target):
            continue
        entry = records.get(canonicalize_name(req.name))
        if not entry or entry['version'] not in req.specifier:
            raise ValueError(str(req))
    return records


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('profile', choices=TORCH)
    parser.add_argument('--generate', action='store_true')
    args = parser.parse_args()
    records = audit(args.folder, args.profile)
    manifest = ROOT / f'windows-{args.profile}.json'
    lock = manifest.with_suffix('.txt')
    lines = ''.join(f"{n}=={v['version']} --hash=sha256:{v['sha256']}\n" for n,v in records.items())
    if args.generate:
        manifest.write_text(json.dumps(records, indent=2, sort_keys=True)+'\n')
        lock.write_text(lines)
    elif records != json.loads(manifest.read_text()) or lines != lock.read_text():
        raise SystemExit('wheelhouse mismatch')
    print(args.profile, len(records), 'compatible wheel tags, SHA256 and dependency closure OK')

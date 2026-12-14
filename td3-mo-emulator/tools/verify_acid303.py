"""Verify the actual build inputs, including the upstream licence and notices."""
import json
import subprocess
import sys
from pathlib import Path

MANIFEST = Path(__file__).with_name('acid303-manifest.json')


def verify(checkout, manifest):
    def git(*args):
        return subprocess.check_output(['git', '-C', checkout, *args], text=True).strip()

    if git('rev-parse', 'HEAD') != manifest['revision']:
        raise ValueError('wrong upstream revision')
    if git('status', '--porcelain', '--untracked-files=all'):
        raise ValueError('upstream checkout not clean')
    files = manifest['files']
    # Hash working-tree bytes, even if Git ignores modifications (e.g. assume-unchanged).
    blobs = git('hash-object', '--no-filters', '--', *files).splitlines()
    for path, actual in zip(files, blobs, strict=True):
        if actual != files[path]:
            raise ValueError(f'blob mismatch for {path}: expected {files[path]}, got {actual}')


if __name__ == '__main__':
    data = json.loads(MANIFEST.read_text())
    if len(sys.argv) != 2:
        sys.exit('usage: verify_acid303.py CHECKOUT | --revision')
    if sys.argv[1:] == ['--revision']:
        print(data['revision'])
    else:
        try:
            verify(sys.argv[1], data)
        except (ValueError, subprocess.CalledProcessError) as error:
            sys.exit(str(error))
        print(f"Verified {len(data['files'])} blobs at {data['revision']}")

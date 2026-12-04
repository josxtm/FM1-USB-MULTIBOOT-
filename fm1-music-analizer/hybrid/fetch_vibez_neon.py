"""Fetch the licensed Vibez source/demo at Dot's exact revision; no rendering."""
import argparse
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path

REVISION = '1d2c708ffedfbe03256e1cc9003c57be417cdfcd'
DEMO_SHA256 = '6bfb9b3715c311f0d5ae522fe276dc6297b97f996c90dfe6cb290944b9eb7e02'
URL = 'https://github.com/alexanderwanyoike/vibez.git'


def fetch(destination):
    destination = Path(destination).absolute()
    if destination.exists(): raise FileExistsError(destination)
    with tempfile.TemporaryDirectory(prefix='.fm1-vibez-', dir=destination.parent) as tmp:
        repo = Path(tmp) / 'source'
        subprocess.run(['git', 'clone', '--filter=blob:none', '--no-checkout', URL, str(repo)], check=True)
        subprocess.run(['git', '-C', str(repo), 'checkout', '--detach', REVISION], check=True)
        head = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
        digest = hashlib.sha256((repo / 'assets' / 'demo.vibez').read_bytes()).hexdigest()
        if head != REVISION or digest != DEMO_SHA256: raise ValueError('revision or demo hash mismatch')
        if destination.exists(): raise FileExistsError(destination)
        os.rename(repo, destination)
    return digest


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('destination')
    args = p.parse_args(); print('Verified demo SHA-256:', fetch(args.destination))


if __name__ == '__main__': main()

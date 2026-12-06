"""Preparar con red; instalar a partir de archivos verificados, sin red."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
HYBRID = HERE.parent
MANIFEST_SHA = '0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52'
PROFILES = ('cpu', 'cu126')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify(path, expected):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode)
            or getattr(info, 'st_file_attributes', 0) & 1024
            or sha(path) != expected):
        raise ValueError(f'SHA-256 o tipo no válido: {path.name}')


def wheel_list(profile):
    lock = json.loads((HERE / 'wheels-win312.json').read_text(encoding='utf-8'))
    return [*lock['common'], lock[profile]]


def verify_models(models):
    verify(models / 'manifest.json', MANIFEST_SHA)
    entries = json.loads((models / 'manifest.json').read_text(encoding='utf-8'))
    for relative, expected in entries.items():
        verify(models / relative, expected)


def prepare(profile, destination):
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp) / 'payload'
        wheels = stage / 'wheels'
        wheels.mkdir(parents=True)
        for row in wheel_list(profile):
            target = wheels / row['filename']
            with urllib.request.urlopen(row['url'], timeout=90) as response, target.open('xb') as f:
                shutil.copyfileobj(response, f, length=1024**2)
            verify(target, row['sha256'])
            print('SHA-256 OK:', target.name, flush=True)
        subprocess.run([sys.executable, '-I', str(HYBRID / 'fetch_dettato.py'),
                        str(stage / 'models')], check=True)
        verify_models(stage / 'models')
        stage.rename(destination)


def isolated_env():
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(('PIP_', 'PYTHON', 'HF_', 'DETTATO_'))}
    env.update(PIP_CONFIG_FILE=os.devnull, PIP_NO_INDEX='1', HF_HUB_OFFLINE='1',
               HF_HUB_DISABLE_TELEMETRY='1', OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='1')
    return env


def default_root():
    return Path(os.environ['LOCALAPPDATA']) / 'FM1Analyzer-WinExperimental'


def install(profile, source, root):
    if sys.platform != 'win32' or platform.machine().upper() not in ('AMD64', 'X86_64'):
        raise RuntimeError('se requiere Windows x86-64')
    if sys.version_info[:3] != (3, 12, 10) or sys.maxsize < 2**32:
        raise RuntimeError('se requiere CPython 3.12.10 x64')
    root = root.absolute()
    if root.exists():
        raise FileExistsError('instalación ya existente: use otra ruta y conserve los trabajos')
    source = source.resolve(strict=True)
    wheels = source / 'wheels'
    rows = wheel_list(profile)
    if {p.name for p in wheels.iterdir()} != {r['filename'] for r in rows}:
        raise ValueError('el conjunto de ruedas no corresponde al perfil fijado')
    for row in rows:
        verify(wheels / row['filename'], row['sha256'])
    verify_models(source / 'models')
    root.mkdir()
    try:
        venv = root / 'venv'
        env = isolated_env()
        subprocess.run([sys.executable, '-I', '-m', 'venv', str(venv)], check=True, env=env)
        python = venv / 'Scripts' / 'python.exe'
        lockfile = root / 'install.lock'
        lockfile.write_text(''.join(f"{r['project']}=={r['version']} --hash=sha256:{r['sha256']}\n"
                                    for r in rows), encoding='ascii')
        cmd = [str(python), '-I', '-m', 'pip', '--isolated', '--disable-pip-version-check']
        subprocess.run([*cmd, 'install', '--no-index', '--no-deps', '--only-binary=:all:',
                        '--require-hashes', '--find-links', str(wheels), '-r', str(lockfile)], check=True, env=env)
        subprocess.run([*cmd, 'check'], check=True, env=env)
        subprocess.run([str(python), '-I', str(HERE / 'control.py'), 'init',
                        '--root', str(root), '--profile', profile,
                        '--models', str(source / 'models')], check=True, env=env)
    except BaseException:
        shutil.rmtree(root)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'install'))
    parser.add_argument('--profile', choices=PROFILES, default='cpu')
    parser.add_argument('--payload', type=Path)
    parser.add_argument('--root', type=Path)
    args = parser.parse_args()
    payload = args.payload or HERE / ('payload-' + args.profile)
    if args.action == 'prepare':
        prepare(args.profile, payload)
    else:
        install(args.profile, payload, args.root or default_root())


if __name__ == '__main__':
    main()

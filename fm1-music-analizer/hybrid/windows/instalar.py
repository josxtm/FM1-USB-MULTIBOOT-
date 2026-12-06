"""Preparar con red; instalar a partir de archivos verificados, sin red."""
import argparse
from contextlib import contextmanager
import ctypes
import errno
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
import uuid
import zipfile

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


def default_root(profile='cpu'):
    name = 'FM1Analyzer-WinExperimental-051'
    if profile != 'cpu':
        name += '-' + profile
    return Path(os.environ['LOCALAPPDATA']) / name


def windows_root(root):
    root = root.expanduser().absolute()
    if len(root.drive) != 2 or any(':' in part for part in root.parts[1:]):
        raise ValueError('se requiere una ruta local sin flujos alternativos')
    for part in (*reversed(root.parents), root):
        if not os.path.lexists(part):
            if part == root:
                break
            raise FileNotFoundError(part)
        info = part.lstat()
        if info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT or not stat.S_ISDIR(info.st_mode):
            raise ValueError('la ruta de instalación requiere directorios sin puntos de reanálisis')
    volume = ctypes.c_wchar_p(root.anchor)
    filesystem = ctypes.create_unicode_buffer(32)
    kernel = ctypes.windll.kernel32
    if (kernel.GetDriveTypeW(volume) != 3 or
            not kernel.GetVolumeInformationW(volume, None, 0, None, None, None, filesystem, len(filesystem))
            or filesystem.value != 'NTFS'):
        raise ValueError('se requiere un volumen NTFS local fijo')
    return root


def preflight_payload(profile, source):
    wheels = source / 'wheels'
    rows = wheel_list(profile)
    if {p.name for p in wheels.iterdir()} != {r['filename'] for r in rows}:
        raise ValueError('el conjunto de ruedas no corresponde al perfil fijado')
    expanded = 0
    for row in rows:
        path = wheels / row['filename']
        verify(path, row['sha256'])
        with zipfile.ZipFile(path) as wheel:
            expanded += sum(info.file_size for info in wheel.infolist())
    models = source / 'models'
    verify_models(models)
    entries = json.loads((models / 'manifest.json').read_text(encoding='utf-8'))
    needed = 2 * expanded + sum((models / path).stat().st_size for path in entries) + 256 * 1024**2
    return wheels, rows, needed


def require_space(path, needed):
    free = shutil.disk_usage(path).free
    if free < needed:
        raise OSError(errno.ENOSPC, f'Espacio insuficiente: hacen falta {needed} B y hay {free} B libres.')


@contextmanager
def install_guard(root):
    import msvcrt

    path = root / '.fm1-install.guard'
    try:
        guard = path.open('x+b')
    except FileExistsError:
        ordinary_file(path)
        guard = path.open('r+b')
    with guard:
        guard.seek(0)
        try:
            msvcrt.locking(guard.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise RuntimeError('Hay una instalación en curso para esta ruta.') from exc
        yield


def ordinary_file(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError('archivo de instalación inseguro')


def read_state(root):
    journal = root / 'instalacion.json'
    if not os.path.lexists(journal):
        raise ValueError('la ruta ya existe sin un registro de instalación consecutivo; elija otra ruta')
    ordinary_file(journal)
    state = json.loads(journal.read_text(encoding='utf-8'))
    attempt = state.get('attempt', '') if isinstance(state, dict) else ''
    if (not isinstance(state, dict) or state.get('schema') != 1 or state.get('profile') not in PROFILES
            or state.get('state') not in ('installing', 'ready')
            or not isinstance(attempt, str) or len(attempt) != 32
            or any(ch not in '0123456789abcdef' for ch in attempt)):
        raise ValueError('registro de instalación no reconocido')
    return state


def write_state(root, state):
    temporary = root / ('.fm1-' + uuid.uuid4().hex + '.tmp')
    try:
        with temporary.open('x', encoding='utf-8') as stream:
            json.dump(state, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, root / 'instalacion.json')
    finally:
        temporary.unlink(missing_ok=True)


def build_environment(attempt, profile, source, wheels, rows):
    venv = attempt / 'venv'
    scratch = attempt / 'tmp'
    scratch.mkdir(mode=0o700)
    env = isolated_env()
    env.update(TEMP=str(scratch), TMP=str(scratch))
    subprocess.run([sys.executable, '-I', '-m', 'venv', str(venv)], check=True, env=env)
    python = venv / 'Scripts' / 'python.exe'
    lockfile = attempt / 'install.lock'
    lockfile.write_text(''.join(f"{r['project']}=={r['version']} --hash=sha256:{r['sha256']}\n"
                                for r in rows), encoding='ascii')
    cmd = [str(python), '-I', '-m', 'pip', '--isolated', '--disable-pip-version-check']
    subprocess.run([*cmd, 'install', '--no-index', '--no-deps', '--only-binary=:all:',
                    '--require-hashes', '--find-links', str(wheels), '-r', str(lockfile)], check=True, env=env)
    subprocess.run([*cmd, 'check'], check=True, env=env)
    expected = None if profile == 'cpu' else '12.6'
    subprocess.run([str(python), '-I', '-c',
                    f'import torch; assert torch.version.cuda == {expected!r}, torch.version.cuda'],
                   check=True, env=env)
    subprocess.run([str(python), '-I', str(HERE / 'control.py'), 'init',
                    '--root', str(attempt), '--profile', profile,
                    '--models', str(source / 'models')], check=True, env=env)
    shutil.rmtree(scratch)


def install(profile, source, root, *, recover=False):
    if sys.platform != 'win32' or platform.machine().upper() not in ('AMD64', 'X86_64'):
        raise RuntimeError('se requiere Windows x86-64')
    if sys.version_info[:3] != (3, 12, 10) or sys.maxsize < 2**32:
        raise RuntimeError('se requiere CPython 3.12.10 x64')
    root = windows_root(root)
    if root.exists() and not recover:
        raise FileExistsError('instalación ya existente: use otra ruta o --recover si se interrumpió')
    if recover and not root.exists():
        raise FileNotFoundError('no hay instalación que recuperar')
    source = source.resolve(strict=True)
    wheels, rows, needed = preflight_payload(profile, source)
    require_space(root.parent, needed)
    if not recover:
        root.mkdir(mode=0o700)
    with install_guard(root):
        if recover:
            state = read_state(root)
            if state['state'] != 'installing' or state['profile'] != profile:
                raise ValueError('solo se recupera una instalación interrumpida del mismo perfil')
        state = {'schema': 1, 'profile': profile, 'state': 'installing', 'attempt': uuid.uuid4().hex}
        write_state(root, state)
        attempt = root / ('intento-' + state['attempt'])
        attempt.mkdir(mode=0o700)
        try:
            build_environment(attempt, profile, source, wheels, rows)
        except BaseException:
            print('Instalación interrumpida. Repita con --recover y el mismo perfil y payload.', file=sys.stderr)
            raise
        write_state(root, {**state, 'state': 'ready'})
    print(f'Instalación {profile} lista en {root}.')
    print(f'Token local: {attempt / "private" / "token"}')
    print(f'Certificado público: {attempt / "private" / "server.crt"}')
    return attempt


def operate(action, profile, root):
    root = windows_root(root)
    state = read_state(root)
    if state['state'] != 'ready' or state['profile'] != profile:
        raise ValueError('el perfil seleccionado no tiene una instalación lista')
    attempt = windows_root(root / ('intento-' + state['attempt']))
    scripts = windows_root(attempt / 'venv' / 'Scripts')
    python = scripts / 'python.exe'
    ordinary_file(python)
    subprocess.run([str(python), '-I',
                    str(HERE / 'control.py'), action, '--root', str(attempt), '--profile', profile],
                   check=True, env=isolated_env())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'install', 'setup', 'start', 'stop', 'diag'))
    parser.add_argument('--profile', choices=PROFILES, default='cpu')
    parser.add_argument('--payload', type=Path)
    parser.add_argument('--root', type=Path)
    parser.add_argument('--download', action='store_true', help='autoriza descargar el payload si falta')
    parser.add_argument('--recover', action='store_true', help='reintenta una instalación interrumpida')
    parser.add_argument('--start', action='store_true', help='arranca el servidor tras instalar')
    args = parser.parse_args()
    payload = args.payload or HERE / ('payload-' + args.profile)
    if args.action == 'prepare':
        prepare(args.profile, payload)
        return
    root = args.root or (Path(os.environ['FM1_INSTALL_ROOT']) if 'FM1_INSTALL_ROOT' in os.environ
                         else default_root(args.profile))
    if args.action in ('start', 'stop', 'diag'):
        operate(args.action, args.profile, root)
        return
    if args.action == 'setup' and not payload.exists():
        allowed = args.download
        if not allowed and sys.stdin.isatty():
            allowed = input(f'Falta el payload para {args.profile}. ¿Descargarlo ahora? [s/N] ').strip().lower() == 's'
        if not allowed:
            raise FileNotFoundError(f'No se encontró el payload local: {payload}')
        print(f'Preparando el perfil {args.profile} en {payload}.', flush=True)
        prepare(args.profile, payload)
    install(args.profile, payload, root, recover=args.recover)
    if args.start:
        operate('start', args.profile, root)


if __name__ == '__main__':
    main()

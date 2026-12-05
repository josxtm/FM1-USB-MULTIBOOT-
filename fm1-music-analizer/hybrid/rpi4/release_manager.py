"""Actualización local verificable de la aplicación; no toca trabajos ni configuración."""
import argparse
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

MODULE = 'fm1-music-analizer/hybrid/'


def verify(source):
    source = Path(source).resolve(strict=True)
    manifest_path = source / 'CANDIDATE-MANIFEST.json'
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError('falta manifiesto regular')
    manifest = json.loads(manifest_path.read_text(encoding='utf8'))
    if manifest.get('name') != 'FM1-MUSIC-ANALIZER-RPI4-ARM64' or not isinstance(manifest.get('files'), dict):
        raise ValueError('manifiesto incompatible')
    listed = manifest['files']
    if len(listed) > 2000 or MODULE + 'rpi4/server.py' not in listed:
        raise ValueError('falta servidor en manifiesto')
    total = 0
    for name, info in listed.items():
        relative = Path(name)
        if relative.is_absolute() or '..' in relative.parts or not relative.parts or not isinstance(info, dict):
            raise ValueError('ruta de manifiesto insegura')
        path = source
        for part in relative.parts:
            path /= part
            if path.is_symlink():
                raise ValueError('enlace simbólico en paquete')
        if not path.is_file() or path.stat().st_size != info.get('bytes'):
            raise ValueError('archivo ausente o tamaño incorrecto')
        total += path.stat().st_size
        if path.stat().st_size > 64 * 1024 * 1024 or total > 256 * 1024 * 1024:
            raise ValueError('paquete demasiado grande')
        if hashlib.sha256(path.read_bytes()).hexdigest() != info.get('sha256'):
            raise ValueError('hash incorrecto')
    tree = source / MODULE
    if not tree.is_dir():
        raise ValueError('aplicación ausente')
    for path in tree.rglob('*'):
        if path.is_symlink():
            raise ValueError('enlace simbólico en aplicación')
        if path.is_file() and path.relative_to(source).as_posix() not in listed:
            raise ValueError('archivo no declarado en aplicación')
        if not path.is_file() and not path.is_dir():
            raise ValueError('archivo especial no permitido')
    return source, manifest


def require_stopped():
    p = subprocess.run(['systemctl', '--user', 'is-active', 'fm1-analizer.service'], capture_output=True, text=True, timeout=10)
    # inactive/failed son estados explícitos; el sistema de usuario no disponible no es evidencia.
    if p.stdout.strip() not in ('inactive', 'failed'):
        raise ValueError('detenga el servicio y compruebe systemd antes de actualizar')


def update(source, base):
    source, manifest = verify(source)
    base = Path(base).resolve(strict=True)
    app = base / 'hybrid'
    if app.is_symlink() or not app.is_dir():
        raise ValueError('instalación anterior ausente o insegura')
    with (base / '.release.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require_stopped()
        stage = Path(tempfile.mkdtemp(prefix='.release-stage-', dir=base))
        backup = base / ('hybrid-backup-' + os.urandom(8).hex())
        moved = False
        try:
            shutil.copytree(source / MODULE, stage / 'hybrid', symlinks=False)
            # Comprobar de nuevo la copia antes del cambio.
            for name, info in manifest['files'].items():
                if name.startswith(MODULE):
                    file = stage / 'hybrid' / name[len(MODULE):]
                    if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != info['sha256']:
                        raise ValueError('copia no íntegra')
            os.rename(app, backup)
            moved = True
            os.rename(stage / 'hybrid', app)
            moved = False
        finally:
            if moved:
                os.rename(backup, app)
            shutil.rmtree(stage)
    return backup.name


def rollback(base, backup_name):
    base = Path(base).resolve(strict=True)
    if not backup_name.startswith('hybrid-backup-') or Path(backup_name).name != backup_name:
        raise ValueError('nombre de respaldo inválido')
    backup = base / backup_name
    app = base / 'hybrid'
    if backup.is_symlink() or app.is_symlink() or not backup.is_dir() or (app.exists() and not app.is_dir()):
        raise ValueError('instalación o respaldo inválido')
    with (base / '.release.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require_stopped()
        # Recuperación de interrupción entre mover la aplicación y activar la copia nueva.
        if not app.exists():
            os.rename(backup, app)
            return 'restaurado_sin_version_desplazada'
        displaced = base / ('hybrid-backup-' + os.urandom(8).hex())
        os.rename(app, displaced)
        try:
            os.rename(backup, app)
        except BaseException:
            os.rename(displaced, app)
            raise
    return displaced.name


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('update', 'rollback'))
    parser.add_argument('source_or_backup')
    parser.add_argument('--base', default=str(Path.home()/'.local/share/fm1-analizer'))
    args = parser.parse_args()
    if os.geteuid() == 0:
        raise SystemExit('No ejecutar como root.')
    print(update(args.source_or_backup, args.base) if args.action == 'update' else rollback(args.base, args.source_or_backup))

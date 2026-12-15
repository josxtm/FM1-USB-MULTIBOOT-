"""Restore the pinned L6 QEMU from its original Linux CI ZIP; no GUI or firmware execution."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

ZIP_SHA = '2f1f2e0e3f16852f0a1be26c2f9a275f4c1d7df659059efff75366686a991585'
APP_SHA = '85c9f24a28f1dd63718f40f90e92ccda60d2b5caa66947f4a1f504731d9e7325'
QEMU_SHA = 'ca707edfc3b6c4a47eb241530561a3023241cc53cb94a1b5c83dd64978c1ce0f'
APP = 'L6max-Emulator-x86_64.AppImage'
QEMU = 'usr/share/l6max-emulator/libexec/qemu-system-arm'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def recover(archive, output):
    archive = Path(archive).resolve(strict=True)
    need(archive.is_file() and archive.stat().st_size == 55765881, 'wrong archive size')
    need(digest(archive) == ZIP_SHA, 'wrong archive SHA256')
    out = Path(output).absolute()
    out.mkdir(mode=0o700, exist_ok=False)
    try:
        with zipfile.ZipFile(archive) as z:
            need(sorted(z.namelist()) == sorted([APP, 'SHA256SUMS']), 'unexpected ZIP members')
            info = z.getinfo(APP)
            need(info.file_size == 55765496, 'wrong AppImage size')
            with z.open(info) as src, (out / APP).open('xb') as dst:
                shutil.copyfileobj(src, dst)
        app = out / APP
        need(digest(app) == APP_SHA, 'wrong AppImage SHA256')
        app.chmod(0o700)
        # Execute only the reviewed, pinned AppImage extraction runtime; never AppRun/GUI.
        log = subprocess.run([str(app), '--appimage-extract'], cwd=out,
                             env={'PATH': '/usr/bin:/bin', 'HOME': str(out)},
                             capture_output=True, timeout=30)
        need(log.returncode == 0, 'AppImage extraction failed')
        root = out / 'squashfs-root'
        q = root / QEMU
        need(q.is_file() and not q.is_symlink() and digest(q) == QEMU_SHA, 'wrong QEMU SHA256')
        env = {'PATH': '/usr/bin:/bin', 'HOME': str(out), 'LD_LIBRARY_PATH': str(root / 'usr/lib')}
        version = subprocess.run([str(q), '--version'], env=env, cwd=out, capture_output=True, text=True, timeout=10, check=True).stdout.splitlines()[0]
        machines = subprocess.run([str(q), '-machine', 'help'], env=env, cwd=out, capture_output=True, text=True, timeout=10, check=True).stdout
        need(all(name in machines for name in ('l6max-main', 'l6max-panel')), 'missing custom machines')
        need(digest(archive) == ZIP_SHA, 'source changed')
        result = dict(schema='zoom.l6.engine.recovery/v1', status='ENGINE_RECOVERED_NOT_FIRMWARE_TESTED', archive_sha256=ZIP_SHA, appimage_sha256=APP_SHA, qemu_sha256=QEMU_SHA, qemu_version=version, machines=['l6max-main', 'l6max-panel'])
        (out / 'recovery.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
        return result
    except BaseException:
        shutil.rmtree(out)
        raise

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive')
    p.add_argument('output')
    a = p.parse_args()
    print(json.dumps(recover(a.archive, a.output), sort_keys=True))

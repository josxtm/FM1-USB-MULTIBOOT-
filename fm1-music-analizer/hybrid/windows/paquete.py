"""Empaquetado reproducible de fuentes; sin pesos, audio ni estado de usuario."""
import argparse
import hashlib
from pathlib import Path
import zipfile

from instalar import HYBRID, sha

FILES = (
    'DETTATO-MANIFEST.json', 'event.schema.json', 'adapters.py', 'cuda_device.py', 'evaluate_neon.py',
    'fetch_dettato.py', 'hybrid.py', 'midi_export.py', 'pipeline.py',
    'summarize_fulltrack.py', 'windows_worker.py', 'rpi4/backend_files.py',
    'rpi4/index.html', 'rpi4/run_engine.py', 'rpi4/server.py',
    'windows/INSTALAR.bat', 'windows/INICIAR.bat', 'windows/DETENER.bat',
    'windows/DIAGNOSTICO.bat', 'windows/LEEME.md', 'windows/control.py',
    'windows/instalar.py', 'windows/paquete.py', 'windows/wheels-win312.json',
)


def write(archive, name, data):
    entry = zipfile.ZipInfo(name, (2026, 12, 6, 0, 0, 0))
    entry.external_attr = 0o100644 << 16
    archive.writestr(entry, data, compress_type=zipfile.ZIP_STORED)


def build(output):
    with zipfile.ZipFile(output, 'x') as archive:
        manifest = []
        for name in sorted(FILES):
            path = HYBRID / name
            content = path.read_bytes()
            if name != 'DETTATO-MANIFEST.json':
                content = content.replace(b'\r\n', b'\n')
            if name.endswith('.bat'):
                content = content.replace(b'\n', b'\r\n')
            write(archive, name, content)
            manifest.append(f'{hashlib.sha256(content).hexdigest()}  {name}\n')
        write(archive, 'MANIFIESTO.sha256', ''.join(manifest).encode('ascii'))
    output.with_suffix(output.suffix + '.sha256').write_text(
        f'{sha(output)}  {output.name}\n', encoding='ascii', newline='\n')


def check(folder):
    expected = (folder / 'MANIFIESTO.sha256').read_text(encoding='ascii').splitlines()
    if [row.partition('  ')[2] for row in expected] != sorted(FILES):
        raise ValueError('lista de archivos inesperada')
    present = {p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()}
    if present != {*FILES, 'MANIFIESTO.sha256'}:
        raise ValueError('contenido inesperado')
    for row in expected:
        fingerprint, _, name = row.partition('  ')
        if sha(folder / name) != fingerprint:
            raise ValueError('SHA-256 incorrecto: ' + name)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('build', 'check'))
    p.add_argument('path', type=Path)
    args = p.parse_args()
    (build if args.action == 'build' else check)(args.path)

"""Puesta en marcha del servidor existente: estado privado y TLS obligatorio."""
import argparse
from datetime import datetime, timedelta, timezone
import ipaddress
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'rpi4'), str(HERE.parent)]
from instalar import MANIFEST_SHA, default_root, isolated_env, verify_models
from backend_files import create_private_directory, lock_jobs, require_private, write_metadata


def initialize(root, profile, source):
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    require_private(root, directory=True, owner_rights=True)
    require_private(root.parent, directory=True, owner_rights=True)
    state = create_private_directory(root / 'private')
    create_private_directory(state / 'control')
    create_private_directory(state / 'runtime')
    models = create_private_directory(state / 'models')
    verify_models(source)
    manifest = source / 'manifest.json'
    for name in ['manifest.json', *json.loads(manifest.read_text(encoding='utf-8'))]:
        dest = models / name
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(source / name, dest)
    verify_models(models)
    (state / 'token').write_text(secrets.token_urlsafe(36), encoding='ascii')
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'FM1 localhost')])
    now = datetime.now(timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(minutes=5)).not_valid_after(now + timedelta(days=90))
            .add_extension(x509.SubjectAlternativeName([
                x509.DNSName('localhost'), x509.IPAddress(ipaddress.ip_address('127.0.0.1'))]), False)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), True)
            .sign(key, hashes.SHA256()))
    (state / 'server.key').write_bytes(key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    (state / 'server.crt').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    cfg = dict(bind='127.0.0.1', port=8765, token_file=str(state / 'token'),
               data_dir=str(state / 'jobs'), tls_cert=str(state / 'server.crt'),
               tls_key=str(state / 'server.key'), windows_job_memory_bytes=6 * 1024**3,
               engines={'dettato': dict(model=str(models / 'manifest.json'), sha256=MANIFEST_SHA,
                                        device='cpu' if profile == 'cpu' else 'cuda')})
    write_metadata(state / 'config.json', json.dumps(cfg, indent=2))
    print('Configuración creada en', state)
    print('Huella TLS SHA-256:', cert.fingerprint(hashes.SHA256()).hex())


def session_id(path):
    return require_private(path).read_text(encoding='ascii') if path.exists() else None


def serve(state, nonce, profile):
    from server import create_server
    runtime = state / 'runtime'
    with lock_jobs(runtime):
        settings = json.loads(require_private(state / 'config.json', container=True).read_text(encoding='utf-8-sig'))
        if settings['engines']['dettato']['device'] != ('cuda' if profile == 'cu126' else 'cpu'):
            raise ValueError('el dispositivo configurado no corresponde al perfil instalado')
        verify_models(Path(settings['engines']['dettato']['model']).parent)
        with create_server(settings) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            ready, stop = runtime / 'ready', runtime / 'stop'
            try:
                write_metadata(ready, nonce)
                while thread.is_alive() and session_id(stop) != nonce:
                    time.sleep(0.2)
            finally:
                server.shutdown()
                thread.join()
                ready.unlink(missing_ok=True)
                stop.unlink(missing_ok=True)


def start(root, state, profile):
    runtime = state / 'runtime'
    with lock_jobs(state / 'control'):
        with lock_jobs(runtime):
            for name in ('ready', 'stop', 'service.log'):
                (runtime / name).unlink(missing_ok=True)
        nonce = secrets.token_hex(16)
        with (runtime / 'service.log').open('xb') as log:
            process = subprocess.Popen(
                [sys.executable, '-I', str(HERE / 'control.py'), 'serve',
                 '--root', str(root), '--nonce', nonce, '--profile', profile],
                env=isolated_env(), stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
        deadline = time.monotonic() + 120
        try:
            while time.monotonic() < deadline and process.poll() is None:
                if session_id(runtime / 'ready') == nonce:
                    print('FM1 iniciado. Consulte bind y port en private/config.json.')
                    return
                time.sleep(0.2)
            raise RuntimeError(f'No arrancó FM1; consulte {runtime / "service.log"}')
        except BaseException:
            if process.poll() is None:
                process.terminate()
            process.wait(timeout=15)
            raise


def stop(state):
    runtime = state / 'runtime'
    with lock_jobs(state / 'control'):
        try:
            guard = lock_jobs(runtime)
        except ValueError as exc:
            if str(exc) != 'another service already owns this job directory':
                raise
        else:
            guard.close()
            print('FM1 ya está detenido.')
            return
        nonce = session_id(runtime / 'ready')
        if not nonce:
            raise RuntimeError('No hay sesión propia lista; consulte service.log.')
        write_metadata(runtime / 'stop', nonce)
        for _ in range(150):
            try:
                guard = lock_jobs(runtime)
            except ValueError as exc:
                if str(exc) != 'another service already owns this job directory':
                    raise
                time.sleep(0.2)
            else:
                guard.close()
                print('FM1 detenido.')
                return
        raise RuntimeError('FM1 no confirmó la parada; consulte service.log.')


def diagnose(state, profile):
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes
    import torch
    from cuda_device import configure
    cfg = json.loads(require_private(state / 'config.json', container=True).read_text(encoding='utf-8-sig'))
    verify_models(Path(cfg['engines']['dettato']['model']).parent)
    cert = x509.load_pem_x509_certificate(Path(cfg['tls_cert']).read_bytes())
    print('Perfil:', profile, 'Python:', sys.version.split()[0], 'PyTorch:', torch.__version__)
    print('HTTPS:', cfg['bind'], 'puerto:', cfg['port'])
    print('TLS SHA-256:', cert.fingerprint(hashes.SHA256()).hex(), 'vence:', cert.not_valid_after_utc.isoformat())
    print('Disco libre (B):', shutil.disk_usage(state).free, 'límite del Job (B):', cfg['windows_job_memory_bytes'])
    print('Pesos: SHA-256 verificados.')
    if profile == 'cu126':
        print('Runtime CUDA:', torch.version.cuda, 'código compilado:', torch.cuda.get_arch_list())
        nvidia = shutil.which('nvidia-smi')
        if nvidia:
            subprocess.run([nvidia, '--query-gpu=name,driver_version,memory.total,memory.free',
                            '--format=csv'], check=False, timeout=15)
        else:
            print('nvidia-smi no disponible en PATH.')
        try:
            print('Preflight CUDA:', configure('cuda', torch))
        except (ValueError, RuntimeError) as exc:
            print('Preflight CUDA no superado:', exc)
        print('Diagnóstico sin inferencia. GPU NO VALIDADA.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('init', 'start', 'stop', 'diag', 'serve'))
    p.add_argument('--root', type=Path, default=default_root())
    p.add_argument('--profile', choices=('cpu', 'cu126'), default='cpu')
    p.add_argument('--models', type=Path)
    p.add_argument('--nonce')
    args = p.parse_args()
    root = args.root.absolute()
    if args.action == 'init':
        initialize(root, args.profile, args.models)
        return
    state = require_private(root / 'private', directory=True)
    if args.action == 'start':
        start(root, state, args.profile)
    elif args.action == 'stop':
        stop(state)
    elif args.action == 'diag':
        diagnose(state, args.profile)
    else:
        serve(state, args.nonce, args.profile)


if __name__ == '__main__':
    main()

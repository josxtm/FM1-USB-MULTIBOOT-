"""Prueba Windows NTFS y HTTPS loopback con pesos locales de Dettato."""

import argparse
from contextlib import contextmanager
import hashlib
import http.client
import json
import os
from pathlib import Path
import queue
import secrets
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import time

import win32con
import win32security

from backend_files import create_private_directory, require_private

SERVER = Path(__file__).with_name('server.py')
READY = 'FM1 listo en 127.0.0.1:'


def command(config):
    return [sys.executable, '-X', 'utf8', str(SERVER), '--config', str(config)]


@contextmanager
def start_server(config):
    with subprocess.Popen(command(config), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          encoding='utf-8', errors='replace') as process:
        lines = queue.Queue()

        def read_output():
            for line in process.stdout:
                lines.put(line.rstrip())
            lines.put(None)

        reading = threading.Thread(target=read_output, daemon=True)
        reading.start()
        try:
            output = []
            while True:
                line = lines.get(timeout=20)
                if line is None:
                    raise RuntimeError('\n'.join(output))
                if line.startswith(READY):
                    break
                output.append(line)
            yield process, int(line.removeprefix(READY))
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=10)
            reading.join(timeout=10)


def request(port, trust, method, path, *, token=None, body=None, engine=None, status=200):
    headers = {}
    if token is not None:
        headers['Authorization'] = f'Bearer {token}'
    if engine is not None:
        headers['X-Engine'] = engine
    connection = http.client.HTTPSConnection('localhost', port, context=trust, timeout=10)
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        data = response.read()
        assert response.status == status, (path, response.status, data[:2048])
        return data
    finally:
        connection.close()


def wait_for(api, job, expected, *, timeout=120):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        jobs = json.loads(api('GET', '/api/jobs'))['jobs']
        row = next(item for item in jobs if item['id'] == job)
        if row['state'] == expected:
            return row
        if row['state'] in {'failed', 'completed', 'cancelled', 'interrupted'}:
            raise AssertionError(row)
        time.sleep(0.1)
    raise AssertionError(f'{job} no llegó a {expected}: {row}')


def rejects_startup(config, reason):
    proc = subprocess.run(command(config), capture_output=True, encoding='utf-8', timeout=20)
    assert proc.returncode != 0 and reason in proc.stderr, proc.stderr


def check_ntfs(folder):
    protected = create_private_directory(folder / 'acl-test')
    exposed = protected / 'exposed.txt'
    exposed.write_bytes(b'fixture')
    acl = win32security.GetNamedSecurityInfo(
        str(exposed), win32security.SE_FILE_OBJECT, win32security.DACL_SECURITY_INFORMATION,
    ).GetSecurityDescriptorDacl()
    acl.AddAccessAllowedAce(win32security.ACL_REVISION, win32con.GENERIC_READ,
                            win32security.CreateWellKnownSid(win32security.WinWorldSid, None))
    win32security.SetNamedSecurityInfo(
        str(exposed), win32security.SE_FILE_OBJECT, win32security.DACL_SECURITY_INFORMATION,
        None, None, acl, None,
    )
    ordinary = protected / 'ordinary.txt'
    ordinary.write_bytes(b'fixture')
    require_private(ordinary)
    os.link(ordinary, protected / 'hardlink.txt')
    junction = folder / 'junction'
    subprocess.run(['cmd.exe', '/d', '/c', 'mklink', '/J', str(junction), str(protected)],
                   check=True, capture_output=True)
    for path, is_directory in ((exposed, False), (ordinary, False), (junction, True)):
        try:
            require_private(path, directory=is_directory)
        except ValueError:
            continue
        raise AssertionError(f'La ruta insegura pasó la validación: {path.name}')
    junction.rmdir()
    print('NTFS PASS. Permisos heredados y rechazo de DACL pública, enlace duro y junction.')


def verify(wav, model, model_sha, workspace):
    folder = create_private_directory(workspace / 'private')
    check_ntfs(folder)
    token_file = folder / 'token'
    token = secrets.token_urlsafe(36)
    token_file.write_text(token, encoding='ascii')
    cert, key = folder / 'cert.pem', folder / 'key.pem'
    openssl = shutil.which('openssl') or str(Path(os.environ['ProgramFiles']) / 'Git/usr/bin/openssl.exe')
    subprocess.run([openssl, 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                    '-subj', '/CN=localhost', '-addext', 'subjectAltName=DNS:localhost',
                    '-keyout', str(key), '-out', str(cert)], check=True, capture_output=True)
    config = folder / 'config.json'
    data_dir = folder / 'jobs'
    settings = {'bind': '127.0.0.1', 'port': 0, 'token_file': str(token_file),
                'data_dir': str(data_dir),
                'engines': {'dettato': {'model': str(model.resolve()), 'sha256': model_sha}}}

    def write_config():
        config.write_text(json.dumps(settings), encoding='utf-8')

    write_config()
    rejects_startup(config, 'se requieren certificado TLS')
    settings.update(tls_cert=str(cert), tls_key=str(key))
    write_config()
    trust = ssl.create_default_context(cafile=str(cert))

    def api(method, path, **kwargs):
        return request(port, trust, method, path, token=token, **kwargs)

    def upload():
        return json.loads(api('POST', '/api/jobs', body=wav, engine='dettato', status=201))['id']

    with start_server(config) as (process, port):
        rejects_startup(config, 'another service already owns this job directory')
        request(port, trust, 'GET', '/api/jobs', status=401)
        request(port, trust, 'POST', '/api/jobs', body=wav, engine='dettato', token='wrong', status=401)
        wrong_name = http.client.HTTPSConnection('127.0.0.1', port, context=trust, timeout=10)
        try:
            wrong_name.request('GET', '/')
        except ssl.SSLCertVerificationError:
            pass
        else:
            raise AssertionError('TLS aceptó una identidad ausente del certificado')
        finally:
            wrong_name.close()
        health = json.loads(api('GET', '/api/health'))['diagnostico']
        assert health['ram_available_bytes'] > 0 and health['rss_servidor_bytes'] > 0, health
        api('POST', '/api/jobs', body=b'not a wav', engine='dettato', status=400)

        completed = upload()
        row = wait_for(api, completed, 'completed')
        assert row['device'] == 'cpu' and row['resumen']['notas'] >= 1, row
        results = f'/api/jobs/{completed}/result/'
        events = json.loads(api('GET', results + 'events.json'))
        assert events and api('GET', results + 'events.csv').startswith(b'pitch,')
        assert api('GET', results + 'events.mid').startswith(b'MThd')
        report = json.loads(api('GET', results + 'report.json'))
        assert report['model_sha256'] == model_sha and report['wav_sha256'] == hashlib.sha256(wav).hexdigest()
        assert report['execution_device']['device'] == 'cpu', report
        request(port, trust, 'GET', results + 'events.json', status=401)
        print(f'HTTPS Dettato CPU PASS. {len(events)} eventos, JSON, CSV y MIDI verificados.')

        active = upload()
        wait_for(api, active, 'analysing', timeout=20)
        queued = upload()
        wait_for(api, queued, 'queued', timeout=10)
        api('POST', f'/api/jobs/{queued}/cancel')
        api('POST', f'/api/jobs/{active}/cancel')
        for job in (active, queued):
            wait_for(api, job, 'cancelled', timeout=15)
            api('GET', f'/api/jobs/{job}/result/events.json', status=404)
            assert not (data_dir / job / 'result.zip').exists()

        interrupted = upload()
        wait_for(api, interrupted, 'analysing', timeout=20)
        process.kill()
        process.wait(timeout=10)

    with start_server(config) as (_, port):
        wait_for(api, interrupted, 'interrupted', timeout=10)
        assert not (data_dir / interrupted / 'result.zip').exists()
        api('GET', f'/api/jobs/{interrupted}/result/events.json', status=404)
        api('GET', results + 'events.json')
        print('Cola y recuperación PASS. Bloqueo, cancelación activa y en cola, reinicio y persistencia.')

    settings['engines']['dettato']['device'] = 'cuda'
    write_config()
    with start_server(config) as (_, port):
        cuda = upload()
        row = wait_for(api, cuda, 'failed')
        assert row['device'] == 'cuda', row
        log = json.loads(api('GET', f'/api/jobs/{cuda}/log'))['log']
        assert 'se requiere PyTorch CUDA anterior a 13' in log, log
        api('GET', f'/api/jobs/{cuda}/result/events.json', status=404)
        print('CUDA explícita PASS. Error trazable en el runner CPU y ausencia de resultados.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wav', type=Path)
    parser.add_argument('model', type=Path)
    parser.add_argument('model_sha')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='fm1-windows-') as workspace:
        verify(args.wav.read_bytes(), args.model, args.model_sha, Path(workspace))

"""Ejercer los BAT del ZIP extraído, con instalación vacía y HTTPS verificado."""
import argparse
import errno
import hashlib
import http.client
import io
import json
import math
import os
from pathlib import Path
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch
import wave


def journal(root):
    return json.loads((root / 'instalacion.json').read_text(encoding='utf-8'))


def exercise_recovery(scripts, payload, install, env, bat):
    # Inject a shortfall at the OS free-space read, using the real verified payload.
    sys.path.insert(0, str(scripts))
    try:
        from instalar import install as install_profile
        low_space = install.with_name('FM1 sin espacio')
        with patch('instalar.shutil.disk_usage', return_value=SimpleNamespace(free=0)):
            try:
                install_profile('cpu', payload, low_space)
            except OSError as exc:
                assert exc.errno == errno.ENOSPC, exc
            else:
                raise AssertionError('se admitió una instalación sin espacio')
        assert not low_space.exists()
    finally:
        sys.path.remove(str(scripts))

    corrupt = install.with_name('FM1 payload corrupto')
    (corrupt / 'wheels').mkdir(parents=True)
    wheels = sorted((payload / 'wheels').iterdir())
    for source in wheels[1:]:
        os.link(source, corrupt / 'wheels' / source.name)
    (corrupt / 'wheels' / wheels[0].name).write_bytes(b'rueda alterada')
    corrupt_dest = install.with_name('FM1 destino corrupto')
    failure = bat('INSTALAR', '--root', str(corrupt_dest), '--payload', str(corrupt),
                  check=False, capture_output=True)
    assert failure.returncode and b'SHA-256' in failure.stderr and not corrupt_dest.exists(), failure.stderr
    shutil.rmtree(corrupt)

    command = [sys.executable, '-I', str(scripts / 'instalar.py'), 'install',
               '--root', str(install), '--payload', str(payload)]
    with subprocess.Popen(command, env=env) as process:
        try:
            marker = install / 'instalacion.json'
            deadline = time.monotonic() + 180
            while time.monotonic() < deadline and process.poll() is None:
                if marker.is_file():
                    state = journal(install)
                    original = install / ('intento-' + state['attempt'])
                    if (original / 'venv' / 'pyvenv.cfg').is_file():
                        break
                time.sleep(0.05)
            else:
                raise RuntimeError('el instalador no llegó a crear el entorno para la prueba de interrupción')
            assert state['state'] == 'installing', state
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=15)
    assert journal(install) == state
    assert bat('INICIAR', check=False).returncode != 0
    bat('INSTALAR', '--root', str(install), '--payload', str(payload), '--recover')
    recovered = journal(install)
    assert recovered['state'] == 'ready' and recovered['attempt'] != state['attempt'] and original.is_dir()
    assert bat('INSTALAR', '--root', str(install), '--payload', str(payload), check=False).returncode != 0
    assert bat('INSTALAR', '--root', str(install), '--payload', str(payload), '--recover', check=False).returncode != 0
    assert journal(install) == recovered
    print('PASS: rueda corrupta, espacio insuficiente, interrupción real, recuperación y duplicado.', flush=True)
    return install / ('intento-' + recovered['attempt']) / 'private'

def request(port, trust, method, path, *, token=None, body=None, engine=None, status=200):
    headers = {}
    if token is not None:
        headers['Authorization'] = f'Bearer {token}'
    if engine is not None:
        headers['X-Engine'] = engine
    connection = http.client.HTTPSConnection('localhost', port, context=trust, timeout=15)
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        data = response.read()
        assert response.status == status, (path, response.status, data[:256])
        return data
    finally:
        connection.close()


def wait_for(api, jid, state, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        job = next(j for j in json.loads(api('GET', '/api/jobs'))['jobs'] if j['id'] == jid)
        if job['state'] == state:
            return job
        assert job['state'] not in ('failed', 'interrupted', 'cancelled'), job
        time.sleep(0.25)
    raise RuntimeError(f'Tiempo agotado esperando {state}')


def main(bundle, payload, install):
    scripts = bundle / 'windows'
    env = dict(os.environ, FM1_INSTALL_ROOT=str(install), FM1_BOOTSTRAP_PYTHON=sys.executable)
    env.update({k:'http://127.0.0.1:1' for k in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY')})
    env['NO_PROXY'] = ''
    env['HF_HUB_OFFLINE'] = '1'

    def bat(name, *args, check=True, capture_output=False):
        return subprocess.run(['cmd.exe', '/d', '/c', name + '.bat', *args], cwd=scripts,
                              env=env, timeout=600, check=check, capture_output=capture_output)

    assert not install.exists()
    state = exercise_recovery(scripts, payload, install, env, bat)
    config = state / 'config.json'
    settings = json.loads(config.read_text(encoding='utf-8'))
    assert settings['bind'] == '127.0.0.1'
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        settings['port'] = port = sock.getsockname()[1]
    config.write_text(json.dumps(settings), encoding='utf-8')
    token = (state / 'token').read_text(encoding='ascii')
    trust = ssl.create_default_context(cafile=str(state / 'server.crt'))
    bat('DIAGNOSTICO')

    def api(method, path, **kwargs):
        return request(port, trust, method, path, token=token, **kwargs)

    sample_rate = 22050
    audio = io.BytesIO()
    with wave.open(audio, 'wb') as out:
        out.setparams((1, 2, sample_rate, 0, 'NONE', 'not compressed'))
        out.writeframes(b''.join(struct.pack('<h', int(5000*math.sin(2*math.pi*220*i/sample_rate))
                                               if sample_rate//4 < i < sample_rate*5//4 else 0)
                                 for i in range(sample_rate*2)))
    wav = audio.getvalue()
    bat('INICIAR')
    try:
        # Chain verification, token enforcement and pre-existing UI served.
        request(port, trust, 'GET', '/api/jobs', status=401)
        assert b'MUSIC' in request(port, trust, 'GET', '/').upper()
        assert bat('INICIAR', check=False).returncode != 0
        jid = json.loads(api('POST', '/api/jobs', body=wav, engine='dettato', status=201))['id']
        job = wait_for(api, jid, 'completed', timeout=240)
        assert job['device'] == 'cpu' and job['resumen']['notas'] >= 1
        base = f'/api/jobs/{jid}/result/'
        events = api('GET', base + 'events.json')
        assert json.loads(events)
        assert api('GET', base + 'events.csv').startswith(b'pitch,')
        assert api('GET', base + 'events.mid').startswith(b'MThd')
        report = json.loads(api('GET', base + 'report.json'))
        assert report['model_sha256'] == settings['engines']['dettato']['sha256']
        assert report['wav_sha256'] == hashlib.sha256(wav).hexdigest()
        assert report['execution_device']['device'] == 'cpu'
        print('PASS: inferencia Dettato CPU y cuatro exportaciones HTTPS verificadas.', flush=True)
    finally:
        bat('DETENER')
    # En Windows un puerto cerrado puede dar timeout antes de devolver
    # WSAECONNREFUSED. Compruebe el estado local sin depender de un SYN.
    command = ("$l = @(Get-NetTCPConnection -State Listen -ErrorAction Stop "
               f"| Where-Object LocalPort -eq {port}); "
               "if ($l.Count -ne 0) { throw 'Puerto aún en escucha tras DETENER' }")
    subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', command],
                   check=True, timeout=30, env=env)
    bat('INICIAR')
    try:
        assert api('GET', base + 'events.json') == events
    finally:
        bat('DETENER')
    print('PASS: ZIP instalado, UI original, HTTPS, CPU real sintético, JSON/CSV/MIDI/informe, parada y reinicio.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('bundle', 'payload', 'install'):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    main(args.bundle, args.payload, args.install)

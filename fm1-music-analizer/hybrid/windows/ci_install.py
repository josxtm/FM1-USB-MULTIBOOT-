"""Ejercer los BAT del ZIP extraído, con instalación vacía y HTTPS verificado."""
import argparse
import hashlib
import http.client
import io
import json
import math
import os
from pathlib import Path
import socket
import ssl
import struct
import subprocess
import sys
import time
import wave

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

    def bat(name, *args, check=True):
        return subprocess.run(['cmd.exe', '/d', '/c', name + '.bat', *args], cwd=scripts,
                              env=env, timeout=600, check=check)

    assert not install.exists()
    # cmd.exe has a second level of quotation; cwd is set by subprocess.
    bat('INSTALAR', '--root', str(install), '--payload', str(payload))
    state = install / 'private'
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

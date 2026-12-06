"""Mide una inferencia Dettato bajo cgroup v2; no publica notas ni audio."""
import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from measure_full_run import sample

CGROUP = Path('/sys/fs/cgroup')


def number(path):
    value = path.read_text().strip()
    if not value.isdigit():
        raise ValueError(f'valor cgroup no numérico: {path.name}')
    return int(value)


def pairs(path):
    return {key: int(value) for key, value in (line.split() for line in path.read_text().splitlines())}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def run(mode, wav, models, work):
    wav, models, work = map(Path, (wav, models, work))
    work.mkdir(parents=True, exist_ok=False)
    if number(CGROUP / 'memory.max') != 6 * 1024 ** 3:
        raise ValueError('cgroup privado de 6 GiB no verificado')
    engine = Path(__file__).with_name('pipeline.py' if mode == 'stock' else 'dettato_mmap_experiment.py')
    out = work / 'events-private.zip'
    command = [sys.executable, str(engine), str(wav), '--model', str(models / 'manifest.json'), '--sha256',
               '0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52', '--out', str(out)]
    if mode == 'stock':
        command.extend(['--engine', 'dettato'])
    else:
        command.extend(['--temp-root', str(work)])
    maxima = {k: 0 for k in ('rss', 'pss', 'virtual', 'rss_anon', 'cg_current', 'cg_anon', 'cg_file', 'cg_shmem', 'temporary_bytes')}
    started = time.monotonic(); samples = 0
    before_events = pairs(CGROUP / 'memory.events')
    with (work / 'private.log').open('x') as log:
        proc = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        while proc.poll() is None:
            tree = sample(proc.pid)
            try:
                lines = Path('/proc', str(proc.pid), 'status').read_text().splitlines()
                anon = next(int(x.split()[1])*1024 for x in lines if x.startswith('RssAnon:'))
            except (OSError, StopIteration, ValueError):
                anon = 0
            stat = pairs(CGROUP / 'memory.stat')
            temp = 0
            for path in work.rglob('*.f16'):
                try: temp += path.stat().st_size
                except FileNotFoundError: pass  # el hijo puede limpiar durante el muestreo
            row = {'rss': tree['rss'] or 0, 'pss': tree['pss'] or 0, 'virtual': tree['virtual'] or 0,
                   'rss_anon': anon, 'cg_current': number(CGROUP / 'memory.current'), 'cg_anon': stat['anon'],
                   'cg_file': stat['file'], 'cg_shmem': stat['shmem'], 'temporary_bytes': temp}
            for k, v in row.items(): maxima[k] = max(maxima[k], v)
            samples += 1; time.sleep(.5)
        rc = proc.wait()
    events = pairs(CGROUP / 'memory.events')
    result = {'mode': mode, 'exit_code': rc, 'wall_seconds': time.monotonic()-started, 'samples': samples,
              'sample_interval_seconds': .5, 'maxima': maxima, 'cgroup_peak': number(CGROUP / 'memory.peak'),
              'cgroup_max': number(CGROUP / 'memory.max'), 'memory_events_before': before_events,
              'memory_events_after': events, 'wav_sha256': digest(wav), 'model_manifest_sha256': digest(models/'manifest.json'),
              'remaining_temporary_files': len(list(work.rglob('*.f16'))), 'tmpfs': False,
              'scope': 'cgroup v2 aislado: memory.peak incluye caché de archivos; máximos de componentes no necesariamente simultáneos'}
    if rc == 0:
        with zipfile.ZipFile(out) as z:
            if z.testzip() is not None: raise ValueError('CRC ZIP inválido')
            report = json.loads(z.read('report.json'))
            result['events'] = report['events']; result['quarantined'] = report['rejected_temporal_events']
            result['midi_exported'] = report['midi_exported']; result['midi_abstained'] = report['midi_abstained']
            result['member_sha256'] = {name: hashlib.sha256(z.read(name)).hexdigest() for name in
                ('events.json','events.csv','events.mid','midi-provenance.json','rejected-events.json','consensus.json')}
    (work / 'metrics-public.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    if rc: raise SystemExit(rc)
    if result['remaining_temporary_files']: raise SystemExit('archivos temporales residuales')
    return result


def compare(stock, mapped):
    a, b = (json.loads(Path(x).read_text()) for x in (stock, mapped))
    if a['mode'] != 'stock' or b['mode'] != 'mapped': raise ValueError('modos inválidos')
    if a['exit_code'] != 0 or b['exit_code'] != 0: raise ValueError('inferencia incompleta')
    if a['wav_sha256'] != b['wav_sha256'] or a['model_manifest_sha256'] != b['model_manifest_sha256']:
        raise ValueError('entrada o modelo distintos')
    same = a['member_sha256'] == b['member_sha256']
    r = {'equal_members': same, 'stock_peak': a['cgroup_peak'], 'mapped_peak': b['cgroup_peak'],
         'target_bytes': int(2.5 * 1024**3), 'target_met': b['cgroup_peak'] <= int(2.5 * 1024**3),
         'effective_reduction_observed': b['cgroup_peak'] < a['cgroup_peak'],
         'scope': 'una ejecución por modo, incluye caché; no certifica precisión musical ni reproducibilidad estadística'}
    if not same: raise ValueError('paridad de eventos o exportaciones fallida')
    return r


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); sub = p.add_subparsers(dest='operation', required=True)
    a = sub.add_parser('run'); a.add_argument('--mode', choices=('stock','mapped'), required=True); a.add_argument('--wav', required=True); a.add_argument('--models', required=True); a.add_argument('--work', required=True)
    b = sub.add_parser('compare'); b.add_argument('stock'); b.add_argument('mapped'); b.add_argument('--output', required=True)
    args = p.parse_args()
    if args.operation == 'run': print(json.dumps(run(args.mode,args.wav,args.models,args.work),indent=2))
    else:
        output=Path(args.output)
        with output.open('x') as f: json.dump(compare(args.stock,args.mapped),f,indent=2);f.write('\n')

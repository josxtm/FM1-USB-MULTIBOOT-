"""MSI synthetic QA only. Use msi_backend.py as the Windows entry point."""
import json
import os
from pathlib import Path
import platform
import struct
import sys
import tempfile
import wave
import zipfile
from unittest.mock import patch

from cuda_device import configure
from msi_backend import GIB, windows_memory
from pipeline import digest, run

PIN = '0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52'


def fixture(path):
    # Integer triangle and seeded broadband transients, identical PCM on each host.
    pcm = bytearray()
    seed = 7
    for i in range(96000):
        seed = (1664525 * seed + 1013904223) & 0xffffffff
        phase = i % 24000
        click = ((seed >> 16) - 32768) * max(0, 1200-phase) // 2400
        tone = (abs(i % 200 - 100) - 50) * 90
        pcm.extend(struct.pack('<hh', tone + click, tone + click))
    with wave.open(str(path), 'wb') as out:
        out.setparams((2, 2, 48000, 0, 'NONE', ''))
        out.writeframes(pcm)


def preflight(device, torch, memory):
    total, free = memory
    if not 15*GIB <= total or not 11*GIB <= free <= total:
        raise RuntimeError('RAM below MSI guard')
    if device not in ('cpu', 'cuda'):
        raise ValueError('device')
    expected = '2.6.0+' + ('cu124' if device == 'cuda' else 'cpu')
    if torch.__version__ != expected:
        raise RuntimeError('wrong torch provider')
    if device == 'cuda':
        if torch.version.cuda != '12.4' or not torch.cuda.is_available():
            raise RuntimeError('CUDA 12.4 unavailable')
        if torch.cuda.get_device_capability(0) != (6, 1) or 'GTX 1060' not in torch.cuda.get_device_name(0):
            raise RuntimeError('expected GTX 1060 SM 6.1')
    report = configure(device, torch)
    if device == 'cuda':
        if not report['vram_free_bytes'] <= report['vram_total_bytes'] or report['vram_total_bytes'] < 6*GIB:
            raise RuntimeError('VRAM below MSI guard or inconsistent')
    x = torch.ones((16,16), device=report['device'])
    if (x @ x).sum().item() != 4096:
        raise RuntimeError('provider operator failure')
    if device == 'cuda':
        torch.cuda.synchronize(0)
        # Dettato 2.0.1 explicitly casts GRU inputs and weights to BF16.
        if not torch.cuda.is_bf16_supported(including_emulation=False):
            raise RuntimeError('Dettato CUDA blocked: no native BF16 (Pascal)')
    return dict(report, ram_total=total, ram_available=free, torch=torch.__version__)


def probe(device, root, model):
    if sys.platform != 'win32' or platform.machine().upper() != 'AMD64' or sys.version_info[:2] != (3,12) or struct.calcsize('P') != 8:
        raise RuntimeError('Windows AMD64 Python 3.12 required')
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['OMP_NUM_THREADS'] = '2'
    os.environ['OPENBLAS_NUM_THREADS'] = '1'
    import torch
    from dettato.drums import DrumTranscriber
    hardware = preflight(device, torch, windows_memory())
    completed = []
    original = DrumTranscriber.transcribe

    def observe(instance, audio, *args, **kwargs):
        hits = original(instance, audio, *args, **kwargs)
        completed.append(dict(samples=len(audio), model=instance.last_info.get('model')))
        return hits

    with tempfile.TemporaryDirectory(dir=root) as work:
        wav = Path(work)/'fixture.wav'
        result = Path(work)/'result.zip'
        fixture(wav)
        with patch.object(DrumTranscriber, 'transcribe', observe):
            run(wav, model, PIN, result, engine='dettato', device=device)
        if len(completed) != 1 or completed[0]['samples'] != 88200 or not completed[0]['model']:
            raise RuntimeError('drum inference not confirmed')
        with zipfile.ZipFile(result) as z:
            if z.testzip() is not None:
                raise RuntimeError('archive CRC')
            report = json.loads(z.read('report.json'))
            if report['wav_sha256'] != digest(wav) or report['model_sha256'] != PIN:
                raise RuntimeError('source mismatch')
        summary = dict(hardware=hardware, drums=completed, wav=digest(wav), manifest=PIN,
                       archive=digest(result), confidence=None, selection='BLOCKED_FOR_SELECTION')
        (Path(work)/'summary.json').write_text(json.dumps(summary, indent=2))
        Path(work).rename(Path(root)/device)


if __name__ == '__main__':
    probe(*sys.argv[1:])

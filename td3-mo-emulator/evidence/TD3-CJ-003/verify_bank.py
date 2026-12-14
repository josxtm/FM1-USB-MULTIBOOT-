"""Recheck a completed RC1 run via BankPanel persistence and raw Acid-303 output."""
import io
import json
import math
import struct
import sys
import tempfile
import wave
from pathlib import Path

from td3mo.bank_panel import BankPanel
from td3mo.device import VirtualDevice
from td3mo.native import render_native
from td3mo.track import compile_bank, compile_track
from td3mo.track_audio import digest, render_trace
from tools.check_rc1_track import PATTERNS, RATE, SAMPLES, TRACK, need


def verify(root):
    exe = root / 'build/native_voice'
    track = root / 'track-native'
    need(digest(exe.read_bytes()) == '25e4c3f2ebcf6bd4cfb7e9f4c215e1f5f61612bb22b7efc77e51f68b782bebd0',
         'unexpected native executable')
    editor = BankPanel()
    editor.select_mode('pattern_write')
    for address, pattern in PATTERNS.items():
        editor.select_pattern(*address)
        editor.write_pattern(pattern)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'bank.json'
        editor.save_bank(path)
        panel = BankPanel.load_bank(path)
        saved = path.read_bytes()
    need(saved == editor.bank_snapshot() == panel.bank_snapshot(), 'disk roundtrip mismatch')
    need(digest(saved) == '9f9c516b1f078bcb6963a312e655649ef8c9ae5523c211f9606c3577aaa22fa1',
         'snapshot differs from INT-004')
    sysex = VirtualDevice.from_snapshot(saved).export_bank()
    bank = VirtualDevice()
    bank.import_bank(sysex)
    need(len(sysex) == 64 * 123 and bank.export_bank() == sysex, 'SysEx mismatch')
    panel.select_mode('track_write')
    panel.write_track(TRACK)
    panel.select_mode('track_play')
    need(compile_bank(TRACK, bank) == compile_track(*panel.plan()), 'sequence differs')
    trace = panel.preview(sample_rate=RATE)
    trace_bytes = (track / 'trace.json').read_bytes()
    need(trace == json.loads(trace_bytes) and trace['completed'], 'track differs')
    controls = {'subOsc': .5}
    wav, report = render_trace(trace, RATE, 'native', controls=controls, executable=exe)
    need(report == json.loads((track / 'report.json').read_bytes()), 'report differs')
    need(wav == (track / 'audio.wav').read_bytes(), 'WAV differs')
    need(report['trace_sha256'] == digest(trace_bytes) and report['wav_sha256'] == digest(wav),
         'track hash mismatch')

    # Independently replay the same segments and compare every quantized sample.
    raw = render_native(exe, trace['segments'], RATE, controls)
    need(digest(raw) == report['backend']['f32le_sha256'], 'F32 hash mismatch')
    with wave.open(io.BytesIO(wav)) as reader:
        need((reader.getnchannels(), reader.getsampwidth(), reader.getframerate(), reader.getnframes())
             == (1, 2, RATE, SAMPLES), 'bad WAV geometry')
        pcm = reader.readframes(SAMPLES)
    need(len(raw) == 4*SAMPLES and len(pcm) == 2*SAMPLES, 'truncated samples')
    peak = pcm_peak = 0
    for (x,), (y,) in zip(struct.iter_unpack('<f', raw), struct.iter_unpack('<h', pcm), strict=True):
        need(math.isfinite(x) and abs(x) <= 1 and round(x*32767) == y, 'invalid or clipped sample')
        peak, pcm_peak = max(peak, abs(x)), max(pcm_peak, abs(y))
    need(peak == report['backend']['peak_f32'] and pcm_peak == report['peak_pcm16'] > 0
         and report['clipped_samples'] == 0, 'incorrect levels')
    return dict(status='PASS', snapshot_sha256=digest(saved), sysex_sha256=digest(sysex),
                sysex_bytes=len(sysex), samples_checked=SAMPLES, sample_rate=RATE,
                peak_f32=peak, peak_pcm16=pcm_peak, clipped_samples=report['clipped_samples'],
                midi=trace['midi'], trace_sha256=digest(trace_bytes),
                f32le_sha256=digest(raw), wav_sha256=digest(wav))


if __name__ == '__main__':
    print(json.dumps(verify(Path(sys.argv[1])), indent=2, allow_nan=False))

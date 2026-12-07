"""Opt-in ONNX owner-trace experiment; input audio and outputs stay local.

Example: python run_onset_owner.py song.wav --model nmp.onnx --sha256 HASH --out result.json
This does not change the normal pipeline or certify an improvement.
"""
import argparse
import json
import os
import tempfile
from pathlib import Path

from bp_decoder_trace import owner_candidates, trace_wav
from bp_onset_owner import propose


def propose_trace(trace, audio):
    """Return stock and proposed events, preserving every field except onset."""
    stock = [{'id': i, 'onset': start, 'end': end, 'pitch': pitch,
              'amplitude': amplitude, 'pitch_bends': bends}
             for i, (start, end, pitch, amplitude, bends)
             in enumerate(trace['original_note_events'])]
    candidates = owner_candidates(trace)
    proposed, decisions = propose(stock, candidates, audio)
    if len(stock) != len(proposed):
        raise ValueError('note count changed')
    for before, after in zip(stock, proposed):
        if {k: v for k, v in before.items() if k != 'onset'} != {k: v for k, v in after.items() if k != 'onset'}:
            raise ValueError('note identity, end, or metadata changed')
    return stock, proposed, candidates, decisions


def trace_endings(trace):
    """Report original frame energy around emitted ends without correcting them."""
    from basic_pitch.note_creation import MIDI_OFFSET
    frames = trace['frames']
    report = []
    attack_count = len(trace['masked_intervals'])
    for i, (start, end, pitch, _) in enumerate(trace['decoded_notes']):
        lo, hi = max(0, end - 12), min(frames.shape[0], end + 4)
        report.append({'id': i, 'decoder_stage': 'attack' if i < attack_count else 'melodia',
                       'start_frame': start, 'emitted_end_frame': end,
                       'activation_window_start_frame': lo,
                       'original_frame_activations': [float(v) for v in frames[lo:hi, pitch - MIDI_OFFSET]],
                       'note_off': None, 'acoustic_end': None, 'estimated_end': None})
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('wav'); p.add_argument('--model', required=True)
    p.add_argument('--sha256', required=True); p.add_argument('--out', required=True)
    p.add_argument('--include-ledgers', action='store_true', help='include all per-cell writes; potentially very large and sensitive')
    args = p.parse_args()
    import librosa
    audio, rate = librosa.load(args.wav, sr=16000, mono=True)
    if rate != 16000: raise ValueError('unexpected sample rate')
    trace = trace_wav(args.wav, args.model, args.sha256)
    stock, proposed, candidates, decisions = propose_trace(trace, audio)
    result = {'status': 'experimental_diagnostic_not_approved', 'wav_sha256': trace['wav_sha256'],
              'model_sha256': trace['model_sha256'], 'decoder_source_sha256': trace['source_sha256'],
              'audio_verifier': 'librosa.load(sr=16000,mono=True)', 'stock': stock,
              'proposed': proposed, 'candidates': candidates, 'decisions': decisions,
              'end_diagnostics': trace_endings(trace), 'candidate_diagnostics': trace['candidates'],
              'melodia_attempts': trace['melodia_attempts']}
    if args.include_ledgers:
        result['attack_writes'] = trace['attack_writes']
        result['melodia_writes'] = trace['melodia_writes']
    target = Path(args.out)
    if target.exists(): raise FileExistsError(target)
    fd, temp = tempfile.mkstemp(prefix='.fm1-owner-', dir=target.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(result, f, allow_nan=False, indent=2); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.link(temp, target)
    finally:
        os.unlink(temp)
    print('Experimental diagnostic saved:', target)


if __name__ == '__main__': main()

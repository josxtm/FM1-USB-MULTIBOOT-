"""Diagnostic acid-style DSP, NOT a circuit model or a calibrated TD-3-MO."""
import argparse
import array
import hashlib
import json
import math
import sys
import wave
from pathlib import Path
from .virtual import schedule, midi_trace


def render(segments, sample_rate=48000, cutoff=0.5, resonance=0.4, sub=0.0, square=False):
    if type(sample_rate) is not int or not 8000 <= sample_rate <= 192000:
        raise ValueError('invalid sample rate')
    if any(not 0 <= x <= 1 for x in (cutoff, resonance, sub)):
        raise ValueError('controls must be normalized')
    if sum(s['samples'] for s in segments) > sample_rate * 120:
        raise ValueError('diagnostic render exceeds 120 seconds')
    phase = env = fe = 0.0
    pitch = 36.0
    states = [0.0] * 4
    pcm = array.array('h')
    attack = 1 - math.exp(-1 / (0.003 * sample_rate))
    release = math.exp(-1 / (0.015 * sample_rate))
    decay = math.exp(-1 / (0.12 * sample_rate))
    glide = 1 - math.exp(-1 / (0.06 * sample_rate))
    for seg in segments:
        gate, target = seg['gate'], seg['note']
        if seg['trigger']:
            pitch, fe = float(target), 1.0
        for _ in range(seg['samples']):
            pitch += (target - pitch) * glide
            hz = 440 * 2 ** ((pitch - 69) / 12)
            phase = (phase + hz / sample_rate) % 2
            p = phase % 1
            osc = (1 if p < .5 else -1) if square else 2*p-1
            osc = osc*(1-sub*.5) + sub*.5*(1 if phase < 1 else -1)
            env = env + (1-env)*attack if gate else env*release
            fe *= decay
            fc = min(sample_rate*.2, 70*2**(cutoff*6 + 2.5*fe + (0.8 if seg['accent'] else 0)))
            a = 1-math.exp(-2*math.pi*fc/sample_rate)
            x = math.tanh(osc - 3.2*resonance*states[-1])
            for i in range(4):
                states[i] += a*(x-states[i]); x = states[i]
            out = math.tanh(x*env*(1.3 if seg['accent'] else 0.9))*.75
            pcm.append(round(out*32767))
    if sys.byteorder != 'little': pcm.byteswap()
    return pcm.tobytes()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('request', type=Path); p.add_argument('wav', type=Path); p.add_argument('report', type=Path)
    args = p.parse_args()
    if len({x.resolve() for x in (args.request,args.wav,args.report)}) != 3:
        p.error('request, WAV and report must be different paths')
    req = json.loads(args.request.read_text())
    sr = req.get('sample_rate',48000)
    seg = schedule(req['steps'], req.get('bpm',120), sr, req.get('triplet',False), req.get('bars',1))
    pcm = render(seg, sr, **req.get('controls',{}))
    with wave.open(str(args.wav),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','not compressed')); w.writeframes(pcm)
    report = dict(schema='td3mo.diagnostic.v1',backend='reference_approximation',hardware_access=False,
                  sample_rate=sr,samples=len(pcm)//2,wav_sha256=hashlib.sha256(args.wav.read_bytes()).hexdigest(),
                  segments=seg,midi=midi_trace(seg),limits=['uncalibrated DSP','not Acid-303','logical gate only','no USB or CV voltage'])
    args.report.write_text(json.dumps(report,indent=2)+'\n')

if __name__ == '__main__': main()

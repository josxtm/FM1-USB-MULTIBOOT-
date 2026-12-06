"""Frozen PCM phase-innovation sidecar. Emits attack hypotheses, never notes."""
import argparse
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from scipy import signal
import soundfile as sf

RATE = 11025
HOP = 22
HARMONICS = 4
HANN_SECONDS = .026
FLANK = 9  # ~18 ms; second point ~30 ms from the candidate
DRIFT = 6
MIN_PHASE = .75
MAX_DRIFT = .80
MIN_HARMONICS = 2
MIN_GAIN = 1.18
FRAME_REFRACTORY = 14  # ~28 ms; not a tempo prior
STOCK_EXCLUSION = .050
TEST_SEED = 170052


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def write(path, data):
    with open(path, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, separators=(',', ':'), sort_keys=True, allow_nan=False)
        f.write('\n')


def analyze_pitch(y, pitch, rate=RATE):
    """Fit complex harmonic flanks, extrapolate each to the cut, score reset."""
    if len(y) // HOP < 2 * (FLANK + DRIFT):
        return []
    f0 = 440 * 2 ** ((pitch - 69) / 12)
    indices = np.arange(len(y))
    w = signal.windows.hann(int(round(HANN_SECONDS * rate)) // 2 * 2 + 1)
    w /= w.sum()
    z = np.stack([signal.fftconvolve(y * np.exp(-2j*np.pi*f0*h*indices/rate),
                                    w, mode='same')[::HOP]
                  for h in range(1, HARMONICS+1)])
    k = np.arange(FLANK+DRIFT, z.shape[1]-FLANK-DRIFT)
    left0, left = z[:, k-FLANK-DRIFT], z[:, k-FLANK]
    right, right1 = z[:, k+FLANK], z[:, k+FLANK+DRIFT]
    d0 = np.angle(left*left0.conj()); d1 = np.angle(right1*right.conj())
    pre = left*np.exp(1j*d0*(FLANK/DRIFT))
    post = right*np.exp(-1j*d1*(FLANK/DRIFT))
    phase = np.abs(np.angle(post * pre.conj()))
    both = np.minimum(np.abs(pre), np.abs(post))
    floor = max(0.00005, .025 * float(np.quantile(np.abs(z[0]), .95)))
    coherent = ((both >= floor) & (np.abs(d0) <= MAX_DRIFT) &
                (np.abs(d1) <= MAX_DRIFT) & (np.abs(d0-d1) <= MAX_DRIFT))
    novelty = np.sum(coherent & (phase >= MIN_PHASE), axis=0)
    # Gain corroboration; it cannot by itself emit a candidate.
    gain = np.linalg.norm(post,axis=0) / np.maximum(floor, np.linalg.norm(pre,axis=0))
    score = np.where((novelty >= MIN_HARMONICS) & (gain >= MIN_GAIN),
                     np.sum(np.where(coherent, phase**2, 0), axis=0) * np.minimum(gain, 3.),
                     0)
    peaks, _ = signal.find_peaks(np.r_[0.,score,0.], height=1e-10, distance=FRAME_REFRACTORY)
    return [(float(k[j-1]*HOP/rate), float(score[j-1])) for j in peaks]


def stock_notes(stock):
    return [{'p':int(n['pitch']), 'on':float(n['onset']), 'off':float(n['end'])}
            for n in stock['grouped']]


def proposals(y, sr, anchors):
    from math import gcd
    d = gcd(RATE, sr)
    y = signal.resample_poly(y.mean(axis=1), RATE//d, sr//d)
    results = []
    for p in sorted({n['p'] for n in anchors if 28<=n['p']<=84}):
        rows = [n for n in anchors if n['p']==p]
        for t, score in analyze_pitch(y, p):
            # Require active stock support at this pitch. Never invent a pitch or extend a note.
            if (not any(n['on'] < t < n['off'] for n in rows) or
                    any(abs(t-n['on'])<=STOCK_EXCLUSION for n in rows)):
                continue
            results.append({'p':p,'on':t,'score':score,'off':None})
    return sorted(results, key=lambda x:(x['on'],x['p']))


def fixture(kind, i):
    """Procedurally generated controls; labels returned separately, never read by detector."""
    rng = np.random.default_rng(TEST_SEED + i)
    p = int(rng.choice([36,40,43,47,51,55]))
    f = 440.*2**((p-69)/12)
    time = np.arange(RATE*3//5)/RATE
    start = .080
    event = float(rng.uniform(.160,.195))  # deliberately aperiodic across fixtures
    release = event + float(rng.uniform(.065,.110))
    phi = rng.uniform(-np.pi,np.pi)
    strength = np.array([1.,.53,.39,.30])*rng.uniform(.8,1.2,4)
    if kind=='echo':
        release = start+.061
    def gate(begin,end,attack=.011):
        return np.clip((time-begin)/attack,0,1)*np.clip((end-time)/.019,0,1)
    def carrier(phase):
        return sum(a*np.sin((h+1)*phase+.37*h) for h,a in enumerate(strength))
    osc=2*np.pi*f*time+phi
    first=.115*gate(start,release)*carrier(osc)
    if kind in {'continuous_gate','gain_modulation'}:
        # Exact observation collision: same signal, different cause and target label.
        changes = time>=event
        y = first * np.where(changes, .19 + .81*np.minimum(1.,np.maximum(0,(time-event)/.016)), 1.)
    elif kind=='reset_gate':
        # Reset oscillator and amplitude, different depth per fixture.
        phase_jump = rng.uniform(.7,2.4)
        after = .175*gate(event,release,.012)*carrier(osc+phase_jump)
        y = np.where(time<event,first,after)
    elif kind=='tremolo_vibrato':
        y = .115*gate(start,release)*(1+.52*np.sin(2*np.pi*7.7*time))*carrier(
            osc+.40*np.sin(2*np.pi*7.3*time))
    elif kind=='echo':
        lag=round((event-start)*RATE)
        y=first+np.r_[np.zeros(lag),first[:-lag]]*.71
    elif kind=='sustain':
        y=first
    else:
        raise ValueError(kind)
    # Same seed/noise across the exact observation pair.
    y += rng.normal(0,.0008,len(y))
    return y, p, start, event, release


KINDS = ('reset_gate','continuous_gate','sustain','gain_modulation','tremolo_vibrato','echo')


def run_controls():
    aggregate = []
    for kind in KINDS:
        for i in range(24):
            y,p,s,t,e = fixture(kind,i)
            pred = proposals(y[:,None], RATE,[{'p':p,'on':s,'off':.50}])
            aggregate.append({'kind':kind,'fixture':i,'candidates':pred})
    return aggregate


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--case', action='append', nargs=3, metavar=('ID','WAV','STOCK'))
    a.add_argument('--output', type=Path, required=True)
    opt=a.parse_args()
    cases={}
    begin=time.perf_counter()
    controls=run_controls()
    control_secs=time.perf_counter()-begin
    for name,wav,stock in opt.case or []:
        cfg=json.loads(Path(stock).read_bytes())
        wav_hash=sha(wav)
        if cfg['wav_sha256'] != wav_hash:
            raise ValueError(f'{name}: exact WAV for stock capture required')
        y,sr=sf.read(wav,always_2d=True)
        if y.ndim!=2 or len(y)>120*sr or not np.isfinite(y).all():
            raise ValueError('unsupported PCM')
        notes=stock_notes(cfg)
        beg=time.perf_counter()
        pred=proposals(y,sr,notes)
        cases[name]={'seconds_inference':time.perf_counter()-beg,'duration':len(y)/sr,
                     'wav_sha256':wav_hash,'stock_sha256':sha(stock),
                     'stock':notes,'proposals':pred}
    write(opt.output,{'cases':cases,'controls':controls,'seconds_controls':control_secs,
                      'mechanism_sha256':sha(__file__)})
    print('sha256',sha(opt.output))


if __name__=='__main__':
    main()

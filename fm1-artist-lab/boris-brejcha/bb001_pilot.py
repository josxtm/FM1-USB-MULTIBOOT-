"""BB-001 pilot. Read private T05 ZIP in memory. Emit only sanitized aggregate JSON."""
import argparse
import hashlib
import io
import json
import platform
import struct
import zipfile

import numpy as np
import scipy
from scipy import ndimage, signal
from scipy.io import wavfile

SR = 44100
ZIP_SHA = '1693b939faaecef6a377ba8f767f436e65d7598e6c70217ebef0117449e25006'
MANIFEST_SHA = '6831204e550e3c5437261c659ed5ebab114d7be9f6fe8c35adbdfe34c8e8bac1'
def sha(data):
    return hashlib.sha256(data).hexdigest()

def pcm(raw):
    assert raw[:4] == b'RIFF' and raw[8:12] == b'WAVE'
    i = 12
    while i + 8 <= len(raw):
        kind, n = struct.unpack_from('<4sI', raw, i)
        end = i + 8 + n
        assert end <= len(raw)
        if kind == b'data':
            return raw[i+8:end]
        i = end + n % 2
    raise ValueError('no data chunk')

def bank(path):
    with open(path, 'rb') as f:
        blob = f.read()
    assert sha(blob) == ZIP_SHA, 'ZIP mismatch'
    waves = {}
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        assert z.testzip() is None
        doc = z.read('T05-EVIDENCE.json')
        assert sha(doc) == MANIFEST_SHA
        refs = json.loads(doc)['refs']
        for r in refs:
            k = r['id']
            raw = z.read('wav/' + k + '.wav')
            assert sha(raw) == r['wav_sha256'] and sha(pcm(raw)) == r['pcm_sha256']
            rate, x = wavfile.read(io.BytesIO(raw))
            assert rate == r['rate_hz'] == SR and len(x) == r['frames']
            assert (1 if x.ndim == 1 else x.shape[1]) == r['channels']
            if x.dtype == np.int16:
                x = x.astype(float) / 32768
            else:
                assert x.dtype == np.float32
                x = x.astype(float)
            assert np.isfinite(x).all() and 0 < np.abs(x).max() < 1 and k not in waves
            waves[k] = (r, x)
        assert len(waves) == 16
    return waves

def db(n, d):
    return float(10*np.log10(max(n, 1e-26)/max(d, 1e-26)))

def p2(x):
    return float(np.sum(x*x))

def describe(r, x):
    # RMS by 10-ms blocks, averaged across channels prior to peak/threshold.
    w = SR // 100
    y = x[:len(x)//w*w].reshape(-1, w, r['channels'])
    rms = np.sqrt(np.mean(y*y, axis=(1,2)))
    hit = np.flatnonzero(rms >= .1 * rms.max())
    hi = np.flatnonzero(rms >= .9 * rms.max())
    t1 = hit[0]
    # Span at -20 dB describes this recording, not gate/release.
    return {'rise_10_to_90_ms':int(10*(hi[0]-t1)),
            'span_minus_20_db_ms':int(10*(hit[-1]+1-t1)),
            'clip_rms_dbfs':round(db(p2(x),x.size),2)}

def cut(waves, k, shift=0):
    r, x = waves[k]
    t = r['command_start_frame']
    assert isinstance(t, int)
    y = x[t:t+SR]
    if y.ndim == 2:
        y = y.mean(axis=1)
    y = np.pad(y, (shift, max(0, SR - y.size)))[:SR]
    return y

def hpss(mix):
    _, _, z = signal.stft(mix, fs=SR, nperseg=2048, noverlap=1792)
    a = np.abs(z)
    h = ndimage.median_filter(a, size=(1, 31))
    p = ndimage.median_filter(a, size=(17, 1))
    w = np.divide(p*p, h*h+p*p, out=np.zeros_like(p), where=(h*h+p*p)>0)
    _, kick = signal.istft(w*z, fs=SR, nperseg=2048, noverlap=1792)
    return kick[:len(mix)]

def sc(est, target):
    return round(db(p2(target), p2(target-est)),2)

def trial(waves, varied, isolated_delay):
    # Four-plus-four half-second beat trips, fixed grid known by fixture design.
    # No separated stem, note or level is supplied to either estimator.
    step = SR//2
    bass = np.zeros(step*8)
    kick = np.zeros_like(bass)
    for i in range(8):
        bkey = ('x0x_acid_bass_36', 'sloopdx_fm_bass_43')[i%2] if varied else 'x0x_acid_bass_36'
        shift = round(.055*SR) if isolated_delay else 0
        b = cut(waves,bkey,shift)[:step]
        k = cut(waves,'x0x_bombo_909_100')[:step]
        bass[i*step:(i+1)*step] = .45*b
        kick[i*step:(i+1)*step] = .45*k
    mix = bass + kick
    estimates = {'HPSS':hpss(mix)}
    # Optimistic repeated-kick baseline: train on first four beats only, use
    # their phase-aligned median waveform, evaluated on the other four.
    had = np.median(mix[:4*step].reshape(4,step), axis=0)
    estimates['PLANTILLA_REPETIDA_REJILLA_DADA'] = np.tile(had,8)
    sl = slice(4*step,None)
    return {name:{'kick_snr_db':sc(est[sl],kick[sl]),
                  'bass_snr_db':sc(mix[sl]-est[sl],bass[sl]),
                  'bass_input_snr_db':sc(mix[sl],bass[sl]),
                  'kick_input_snr_db':sc(mix[sl],kick[sl])}
            for name,est in estimates.items()}


def pitch_axes(y):
    # Explicitly two candidates: strongest low partial and repeating waveform.
    # A partial is NOT necessarily the fundamental; do not aggregate into key.
    x = y[round(.18*SR):round(.40*SR)]
    x = x - x.mean()
    aa = np.abs(np.fft.rfft(x*np.hanning(len(x)), n=65536))
    ff = np.fft.rfftfreq(65536, 1/SR)
    idx = np.flatnonzero((ff >= 25) & (ff <= 400))
    strongest = ff[idx[np.argmax(aa[idx])]]
    corr = signal.correlate(x,x,method='fft')[len(x)-1:]
    lag = signal.find_peaks(corr)[0]
    lag = lag[(lag >= round(SR/250)) & (lag <= round(SR/32))]
    lag = lag[corr[lag] >= .75*corr[0]]
    return float(strongest), (float(SR/lag[0]) if lag.size else None)

def early_attack(y):
    w = round(.005*SR)
    blocks = y[:len(y)//w*w].reshape(-1,w)
    rms = np.sqrt(np.mean(blocks*blocks,axis=1))
    seq = rms[:round(.19*SR/w)]
    ir = np.flatnonzero(seq >= .1 * max(seq))[0]
    nfft = 512
    mags = np.abs(np.fft.rfft(blocks*np.hanning(w), n=nfft))
    flux = np.maximum(0,np.diff(mags,axis=0,prepend=np.zeros((1,mags.shape[1])))).sum(axis=1)
    f = flux[:round(.19*SR/w)]
    jf = np.flatnonzero(f >= .15 * max(f))[0]
    return np.array([ir,jf])*w*1000/SR

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('t05_zip')
    args = parser.parse_args()
    waves = bank(args.t05_zip)
    # Test that clipping and near-zero are not hidden by casting or averaging.
    fam = {}
    for r,x in waves.values():
        fam.setdefault(r['firmware']+':'+r['family'],[]).append(describe(r,x))
    report = {}
    for key, group in fam.items():
        report[key] = {k:[min(v[k] for v in group),max(v[k] for v in group)] for k in group[0]}
    out = {'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},
           'wav_pcm_hash_and_geometry_matches':len(waves),'families':report,'synthetic_mixes':{}}
    for v,d,label in [(False,False,'repetitivo_simultaneo'),(True,False,'alterno_simultaneo'),(True,True,'alterno_bajo_55ms')]:
        out['synthetic_mixes'][label] = trial(waves,v,d)
    out['isolated_tone_checks'] = {}
    out['isolated_shift_check_ms'] = {}
    for family, ids in {'X0X':('x0x_acid_bass_36','x0x_acid_bass_43'),
                        'sloopDX':('sloopdx_fm_bass_36','sloopdx_fm_bass_43')}.items():
        cents = {'strongest_partial':[], 'repeat_period':[]}
        shifts = []
        for k in ids:
            x = cut(waves,k)
            m = waves[k][0]['midi_note']
            hz = 440*2**((m-69)/12)
            shifts.append([round(float(t),2) for t in early_attack(cut(waves,k,round(.055*SR)))-early_attack(x)])
            for axis, inferred in zip(cents,pitch_axes(x)):
                cents[axis].append(None if inferred is None else round(float(1200*np.log2(inferred/hz)),1))
        out['isolated_tone_checks'][family] = cents
        out['isolated_shift_check_ms'][family] = shifts
    print(json.dumps(out, indent=2, sort_keys=True))
if __name__ == '__main__':
    main()

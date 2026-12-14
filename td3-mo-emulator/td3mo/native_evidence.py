"""Read-only validation of native session metadata, not executable authentication."""
import math
import re

HEX = re.compile(r'[0-9a-f]{64}')
DEFAULTS = dict(cutoff=.5, resonance=.5, envMod=.5, decay=.5, accent=.5,
                volume=.7, square=0, devilFish=1, overdrive=0, slideTime=0,
                softAttack=.2, normalDecay=.2, accentDecay=.27, filterTracking=0,
                filterFM=0, accentSweep=2, sweepSpeed=1, muffler=0, waveOff=0, subOsc=0)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_native(report, request, executable_pin):
    """Require independent executable pin; F32 is recorded, not independently read."""
    backend = report['backend']
    require(isinstance(executable_pin, str) and HEX.fullmatch(executable_pin), 'external native executable pin required')
    require(set(backend) == {'kind','calibrated','executable_sha256','controls','f32le_sha256','peak_f32'}, 'invalid native backend fields')
    require(backend['kind'] == 'external_native_unverified' and backend['calibrated'] is False, 'unsupported native backend')
    require(backend['executable_sha256'] == executable_pin, 'native executable pin mismatch')
    require(isinstance(backend['f32le_sha256'], str) and HEX.fullmatch(backend['f32le_sha256']), 'invalid F32 digest')
    supplied = request.get('controls', {})
    require(isinstance(supplied, dict) and not set(supplied)-DEFAULTS.keys(), 'unknown native controls')
    expected = DEFAULTS | supplied
    actual = backend['controls']
    require(isinstance(actual, dict) and set(actual) == set(expected), 'invalid native controls')
    for key, value in expected.items():
        hi = 2 if key in ('accentSweep','sweepSpeed','muffler') else 1
        discrete = key in ('square','devilFish','waveOff','accentSweep','sweepSpeed','muffler')
        for v in (value, actual[key]):
            require(type(v) in (int,float,bool) and math.isfinite(v) and 0 <= v <= hi and (not discrete or v == int(v)), 'native control out of range')
        require(value == actual[key], 'native controls do not match request')
    peak = backend['peak_f32']; clips = report['clipped_samples']; count = report['samples']
    require(type(peak) in (int,float) and math.isfinite(peak) and peak >= 0, 'invalid F32 peak')
    require(type(count) is int and count > 0 and type(clips) is int and 0 <= clips <= count, 'invalid clip count')
    require((peak > 1) == (clips > 0), 'inconsistent clipping metadata')
    return dict(kind=backend['kind'], executable_sha256=executable_pin,
                f32le_sha256=backend['f32le_sha256'], f32_bytes_verified=False,
                executable_bytes_verified=False, calibrated=False)

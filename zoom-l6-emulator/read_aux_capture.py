"""Read an explicitly tagged SAI3 capture; never certify physical AUX routing."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import numpy as np


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def inspect(path, expected_sha, seconds):
    require(type(seconds) is int and 1 <= seconds <= 60, 'seconds must be 1..60')
    path = Path(path)
    frames = 48000 * seconds
    size = 16 + frames * 8
    require(path.is_file() and not path.is_symlink(), 'not a regular capture file')
    require(path.stat().st_size == size, 'incomplete or oversized capture')
    with path.open('rb') as f:
        raw = f.read(size + 1)
    require(len(raw) == size, 'capture size changed')
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == expected_sha, 'capture SHA mismatch')
    magic, rate, lanes, encoding = struct.unpack('<4sIII', raw[:16])
    require((magic, rate, lanes, encoding) == (b'L6A3', 48000, 2, 1), 'not tagged SAI3 s32le')
    x = np.frombuffer(raw, dtype='<i4', offset=16).reshape(-1, 2).astype(np.float64) / 2147483648
    return {'schema': 'zoom.l6.sai3.readback/v1', 'status': 'FORMAT_AND_HASH_VERIFIED',
            'sha256': digest, 'frames': frames, 'rate': rate, 'lanes': lanes,
            'peak': np.max(np.abs(x), axis=0).tolist(),
            'rms': np.sqrt(np.mean(x*x, axis=0)).tolist(),
            'nonzero_words': np.count_nonzero(x, axis=0).tolist(),
            'continuous_timing_verified': False, 'physical_aux_verified': False,
            'execution_authenticity_verified': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('capture')
    p.add_argument('--sha256', required=True)
    p.add_argument('--seconds', required=True, type=int)
    a = p.parse_args()
    print(json.dumps(inspect(a.capture, a.sha256, a.seconds), sort_keys=True))

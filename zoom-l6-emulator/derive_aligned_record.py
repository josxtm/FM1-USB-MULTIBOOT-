"""Reproduce INIT-022 aligned test from exact INIT-021 recorder diagnostic."""
import argparse
import hashlib
from pathlib import Path
BASE = '4bae96a62ce5bbaf3c3bf56d3378dc3d1ed93f8bc3ebbd2eb2d01f6a8c5827c9'


def derive(source, destination, run_directory):
    s = Path(source).read_text()
    if hashlib.sha256(s.encode()).hexdigest() != BASE:
        raise ValueError('unexpected recorder diagnostic')
    run = Path(run_directory).resolve()
    if run.exists():
        raise FileExistsError(run)
    replacements = [
        ("out=P('/tmp/l6-init021/record')", f'out=P({str(run)!r})'),
        ("refs[1]=y.astype(float);(audio/'channel-1.f32').write_bytes(y.tobytes())", "y=np.tile(y,(20,1));refs[1]=y.astype(float);(audio/'channel-1.f32').write_bytes(y.tobytes())"),
        ('resample_poly(x,160,147,axis=0)*.01', 'resample_poly(x[:44100],160,147,axis=0)*.01'),
        (' link=socket.socketpair();', " need(all(len(v)==48000 for v in refs.values()),'unaligned input timeline');print('ALIGNED_INPUT_FRAMES', {k:len(v) for k,v in refs.items()},flush=True)\n link=socket.socketpair();"),
    ]
    for old, new in replacements:
        if s.count(old) != 1:
            raise ValueError('ambiguous diagnostic replacement')
        s = s.replace(old, new)
    with Path(destination).open('x') as f:
        f.write(s)
    return hashlib.sha256(s.encode()).hexdigest()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    p.add_argument('destination')
    p.add_argument('run_directory')
    a = p.parse_args()
    print(derive(a.source, a.destination, a.run_directory))

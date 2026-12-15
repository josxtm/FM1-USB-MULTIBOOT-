"""Derive a nonperiodic USB transport diagnostic from the pinned INIT-025 probe."""
import argparse, hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');a=p.parse_args()
s=Path(a.source).read_text()
if hashlib.sha256(s.encode()).hexdigest()!='107df53ed0babe683a5773a533c9d7193e90e36f68b99c92027cc219bac12b40':raise ValueError('USB probe pin')
def replace(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ambiguous source context')
 s=s.replace(old,new)
replace('for b in range(4):', 'rng=np.random.default_rng(26001);reference=(rng.integers(-16000,16001,size=(28800,4),dtype=np.int32)<<8).astype("<i4");(out/"reference.s32").write_bytes(reference.tobytes())\n for b in range(4):')
replace("pcm=(np.round(.002*(2**23)*np.column_stack([np.sin(2*np.pi*f*t) for f in tones])).astype('<i4')<<8).astype('<i4')",'pcm=reference[b*7200:(b+1)*7200]')
replace('lengths={}\n  for i in range(frames):','lengths={};packet_log=[]\n  for i in range(frames):')
replace("out_errors.append(o) if o else None\n   if n<0", "out_errors.append(o) if o else None;packet_log.append([o,n])\n   if n<0")
replace("'tone_dbfs_by_lane':db,", "'packet_status':packet_log,")
replace("'alternate':2,'bursts':bursts", "'alternate':2,'reference_sha256':hashlib.sha256(reference.tobytes()).hexdigest(),'source_kind':'nonperiodic synthetic PCM24 tags','bursts':bursts")
with Path(a.output).open('x') as f:f.write(s)
print(hashlib.sha256(s.encode()).hexdigest())

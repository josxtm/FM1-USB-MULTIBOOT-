"""Change only a byte of the second fragment in an ephemeral synthetic copy."""
from pathlib import Path
import subprocess, sys, tempfile
with tempfile.TemporaryDirectory() as d:
    p = Path(d)
    image = bytearray(Path('medium.img').read_bytes())
    image[1063*512+1] ^= 0x80
    (p/'medium.img').write_bytes(image)
    (p/'guest.bin').write_bytes(Path('guest.bin').read_bytes())
    run = subprocess.run([Path(sys.argv[1]).resolve()], cwd=d, capture_output=True,
                         check=True, timeout=30)
    a, b = Path('result.bin').read_bytes(), (p/'result.bin').read_bytes()
    diff = [(i, x, y) for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    print('RAM differences (offset in dump, old, new)', diff)
    if len(a)!=len(b) or len(diff)!=1 or diff[0][0]!=2049 or diff[0][1]^diff[0][2]!=128:
        raise RuntimeError('unexpected RAM delta')
    if run.stdout == Path('guest.trace').read_bytes():
        raise RuntimeError('unchanged trace')

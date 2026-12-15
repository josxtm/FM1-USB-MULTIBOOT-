"""Synthetic negative tests only; never execute Cargo or firmware."""
import os
import pathlib
import subprocess
import sys
import tempfile

script = pathlib.Path(sys.argv[1]).resolve(strict=True)
pin = '96682095feb0a7b1cbc8dcc1c615a9641a84dda2'
with tempfile.TemporaryDirectory() as d:
    p = pathlib.Path(d)
    b = p / 'bin'
    b.mkdir()
    src = p / 'src'
    src.mkdir()
    fw = p / 'L6.BIN'
    fw.write_bytes(b'NOT REAL FIRMWARE')
    out = p / 'run'
    for name, body in {
        'cargo': '#!/bin/sh\necho unexpected-cargo-call >&2\nexit 99\n',
        'git': '#!/bin/sh\ncase "$3" in rev-parse) echo "$FAKE_PIN";; status) printf "%s" "$FAKE_DIRTY";; *) exit 98;; esac\n',
    }.items():
        f = b / name
        f.write_text(body)
        f.chmod(0o700)
    cases = [
        ('wrong revision', 'bad', '', 'BLOCKED: wrong revision'),
        ('dirty checkout', pin, 'M fake', 'BLOCKED: dirty checkout'),
        ('wrong firmware', pin, '', 'BLOCKED: wrong firmware SHA256'),
    ]
    for label, rev, dirty, expected in cases:
        env = dict(os.environ, PATH=str(b) + ':' + os.environ['PATH'], FAKE_PIN=rev, FAKE_DIRTY=dirty)
        result = subprocess.run(['bash', str(script), str(src), str(fw), str(out)], env=env, capture_output=True, text=True)
        if result.returncode != 3 or expected not in result.stderr or out.exists() or 'unexpected-cargo-call' in result.stderr:
            raise RuntimeError((label, result))
        print(label, 'PASS (synthetic negative gate only)', result.returncode, result.stderr.strip())

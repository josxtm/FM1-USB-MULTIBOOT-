"""Optional cross-repo clock check against pinned SEQTIK sources, no admission receipt."""
import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from export_candidates import export
from test_exact_archive import ENGINES, make_archive


PINS = {'json.mjs':'b69cffad3a2b6ba83d818989bc0a9bf1589eb847',
        'clock.mjs':'8d112742f287aff569a3d3565d4ffd0bff69c8cc'}
SCRIPT = r'''
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const [root, file, end] = process.argv.slice(1);
const {parse} = await import(pathToFileURL(join(root,'json.mjs')));
const {projectRow} = await import(pathToFileURL(join(root,'clock.mjs')));
const raw = parse(readFileSync(file));
assert.equal(raw.candidates.length,2);
assert.equal(raw.candidates[0].end.raw,end);
assert.equal(raw.candidates[0].confidence,null);
assert.equal(raw.candidates[1].quarantine,true);
const projected = projectRow(raw.candidates[0],{rate:44100,frames:882000,anchor:null},null,[]);
assert.deepEqual(projected.frames,[877590,882000]);
assert.equal(projected.exactEnd,end==='20.0');
assert.equal(projected.frameErrors[1],end==='20.0'?'0':'-441/10000000000000000');
assert.equal(projected.status,'BLOCKED_ALIGNMENT');
console.log(JSON.stringify(projected));
'''


class ExactConsumerTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('SEQTIK_RP_DIR'),'pinned SEQTIK checkout not supplied')
    def test_exact_export_bytes_to_clock(self):
        rp = Path(os.environ['SEQTIK_RP_DIR']).resolve()
        for name,expected in PINS.items():
            data=(rp/name).read_bytes()
            self.assertEqual(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),expected)
        for family in ENGINES:
            for end in ('19.999999999999999999','20.0'):
                with self.subTest(family=family,end=end), tempfile.TemporaryDirectory() as d:
                    root=Path(d);wav,archive=make_archive(root,family,end)
                    out=root/'exact.json';export(wav,archive,out,exact_time=True)
                    subprocess.run(['node','--input-type=module','-e',SCRIPT,str(rp),str(out),end],check=True)

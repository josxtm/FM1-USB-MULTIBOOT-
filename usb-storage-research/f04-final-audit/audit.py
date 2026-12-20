"""Auditoría de bytes y trazas ya registradas; no ejecuta invitados."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile

def sha(b):
    return hashlib.sha256(b).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def manifest(data):
    entries = {}
    for line in data.decode().splitlines():
        digest, name = line.split('  ',1)
        p = PurePosixPath(name)
        need(re.fullmatch('[a-f0-9]{64}', digest) and not p.is_absolute()
             and '..' not in p.parts and name not in entries, name)
        entries[name] = digest
    return entries

repo, package = map(Path, sys.argv[1:3])
base = 'usb-storage-research/f04-cjav-final/'
root = repo/base
with zipfile.ZipFile(package) as z:
    names = [e.filename for e in z.infolist() if not e.is_dir()]
    need(len(names)==len(set(names)), 'duplicate zip member')
    need(z.testzip() is None, 'CRC')
    need(len(package.read_bytes())==403908 and sha(package.read_bytes())==
         'f419dbdb848d8a4b6dfd2941993925c7f7434f43800dcb609fd2865619f243d6','ZIP pin')
    old = z.read(base+'SHA256SUMS')
    new = (root/'SHA256SUMS').read_bytes()
    need(sha(old)=='69f94c024f70d364ac351ccf1e4cec7cb80ce4c448e8351d3e2b1ffc82a3e419','inner manifest')
    need(sha(new)=='beb365d1ed1de7b51e43b32076e42a1c0ec650819aa709e58aac6f6290e9446f','Git manifest')
    old, new = manifest(old), manifest(new)
    need(len(new)==61 and len(old)==60 and new.keys()-old.keys()=={'CUSTODY.md'}
         and all(new[k]==v for k,v in old.items()),'manifest delta')
    for n,h in new.items():
        need(sha((root/n).read_bytes())==h,n)
    for n in names:
        p=PurePosixPath(n)
        need(not p.is_absolute() and '..' not in p.parts, n)
        if n!=base+'SHA256SUMS':
            need(z.read(n)==(repo/n).read_bytes(),n)
    need(set(base+n for n in old)<=set(names),'incomplete ZIP')
    print(f'CRC PASS, Git 61/61, ZIP 60/60; {len(names)-1}/{len(names)-1} other ZIP entries equal Git.')
ev=root/'evidence'
rows=json.loads((ev/'results.json').read_text())
build=(ev/'f04-build.log').read_text()
names=re.findall(r'^test (\S+) \.\.\. ok$',build,flags=re.M)
need(len(set(names))==7 and '7 passed; 0 failed' in build,'Rust logs')
need(len(rows)==41 and len(list(ev.glob('[0-9][0-9]-*.log')))==41,'attempt count')
for r in rows:
    raw=(ev/r['file']).read_bytes()
    need(sha(raw)==r['sha256'] and r['base_pin'] and r['tree_empty']
         and 0<=r['bytes']<=1048576 and r['seconds']>=0,r['file'])
cases=[(23,24,26,27,29,30,32,33),(10,34),(8,),(9,),(11,),
       (7,11,12,13,14,15),(21,24,27,30,33,36),(3,),(4,5,6),
       (16,17,18,19),(20,21),(37,),(35,36,37)]
need(len(cases)==13 and all((ev/rows[i]['file']).stat().st_size for c in cases for i in c),'case coverage')
need(rows[19]['after']==rows[2]['after'] and rows[20]['after']==rows[21]['after']
     and rows[34]['before']==rows[34]['after'] and rows[35]['after']==rows[36]['after'],'recovery invariants')
for i in [8,9,10,11,34]:
    data=(ev/rows[i]['file']).read_bytes()
    need(b'guest_csw_tag=73' in data and b'accepted=false' in data
         and b'DURABLE' not in data and rows[i]['before']==rows[i]['after'],rows[i]['case'])
data=(ev/rows[37]['file']).read_bytes()
need(data.index(b'errno 28')<data.index(b'full file unchanged')<
     data.index(b'RETRY generation=2, receipts=2'),'ENOSPC progression')
print('13/13 scenario mappings; 41/41 paired logs; 7/7 Rust recorded; post-CSW and recovery invariants PASS.')

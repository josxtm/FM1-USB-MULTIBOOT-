"""Fail-closed private master inspector and synthetic-only integration harness.

The private master layout and approved patch are unavailable. Real ZIP creation is
intentionally blocked until an actual file inventory and regression suite exist.
"""
import argparse, hashlib, json, os, stat, tempfile, zipfile
from pathlib import Path, PurePosixPath

MASTER_SHA256='1822767dcca512bde189b880ec78634f40265135751b583ab94462a820f74cf0'
MAX_FILE=256*1024*1024
MAX_TOTAL=1024*1024*1024

def sha_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def inspect(path,expected_hash,allowed_paths):
    actual=sha_file(path)
    if actual != expected_hash: raise ValueError('master SHA-256 mismatch')
    if not allowed_paths: raise ValueError('an exact file inventory is required')
    entries={}; total=0
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            name=info.filename; p=PurePosixPath(name)
            if not name or '\\' in name or p.is_absolute() or any(x in ('.','..') for x in name.split('/')) or ':' in name or '\x00' in name:
                raise ValueError('unsafe ZIP path')
            if info.is_dir(): continue
            file_type = stat.S_IFMT(info.external_attr >> 16)
            if name in entries or file_type not in (0,stat.S_IFREG) or info.flag_bits & 1:
                raise ValueError('duplicate, symlink or encrypted entry')
            if name not in allowed_paths: raise ValueError('unexpected ZIP member')
            total+=info.file_size
            if info.file_size>MAX_FILE or total>MAX_TOTAL: raise ValueError('archive exceeds size limit')
            content=z.read(info)
            if len(content)!=info.file_size: raise ValueError('invalid ZIP member length')
            entries[name]=hashlib.sha256(content).hexdigest()
    if set(entries)!=set(allowed_paths): raise ValueError('missing ZIP member')
    return {'source_sha256':actual,'files':entries}

def build_synthetic_fixture(source,expected_hash,inventory,addition_name,addition,output):
    """Only a synthetic proof of staging; never accepts the private master."""
    if expected_hash==MASTER_SHA256 or sha_file(source)==MASTER_SHA256: raise ValueError('real master integration is blocked')
    out=Path(output)
    if 'v2.78' in out.name.lower(): raise ValueError('fixture cannot be named v2.78')
    if out.exists(): raise FileExistsError(out)
    if addition_name not in ('TEST_ONLY/component.txt',): raise ValueError('fixture addition not allowed')
    record=inspect(source,expected_hash,inventory)
    if addition_name in record['files'] or 'TEST_ONLY/manifest.json' in record['files']: raise ValueError('fixture name collision')
    manifest={'status':'SYNTHETIC TEST ONLY','source_sha256':record['source_sha256'],'original_files':record['files'],'added':{addition_name:hashlib.sha256(addition).hexdigest()},'rollback':'retain original source ZIP'}
    out.parent.mkdir(parents=True,exist_ok=True); tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=out.parent,prefix='.fixture-',delete=False) as f:
            tmp=Path(f.name)
            with zipfile.ZipFile(source) as src,zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as dst:
                for name in sorted(record['files']): dst.writestr(name,src.read(name))
                dst.writestr(addition_name,addition)
                dst.writestr('TEST_ONLY/manifest.json',json.dumps(manifest,indent=2))
            f.flush(); os.fsync(f.fileno())
        with zipfile.ZipFile(tmp) as z:
            if z.testzip() is not None: raise ValueError('candidate verification failed')
            for name,sha in record['files'].items():
                if hashlib.sha256(z.read(name)).hexdigest()!=sha: raise ValueError('original data changed')
        if sha_file(source)!=expected_hash: raise RuntimeError('source changed concurrently')
        os.link(tmp,out)
    finally:
        if tmp is not None: tmp.unlink(missing_ok=True)
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('master'); p.add_argument('--inventory',required=True,help='JSON list of exact expected file paths')
    a=p.parse_args(); print(json.dumps(inspect(a.master,MASTER_SHA256,json.loads(Path(a.inventory).read_text())),indent=2)); print('BLOCKED: no approved patch or verified regression suite for this master')
if __name__=='__main__': main()

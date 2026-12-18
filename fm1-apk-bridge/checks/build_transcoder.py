"""Compile only exact pinned NetUMP transcoder sources on trusted local Linux."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

PINS = {
    'UMP_Transcoder.c': '1a19556022f077e7d113a8d31ef80e8a2059d4c1',
    'UMP_Transcoder.h': '0e7a1b99b906c217c57b584eea52ba608e875078',
}

def build(source, output):
    verified = {}
    for name,pin in PINS.items():
        path=source/name
        if path.is_symlink() or not path.is_file():
            raise ValueError('missing or symlink: '+name)
        raw=path.read_bytes()
        if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=pin:
            raise ValueError('source pin mismatch: '+name)
        verified[name]=raw
    output.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,raw in verified.items():
        (output/name).write_bytes(raw)
    library=output/'libfab-transcoder.so'
    command=['gcc','-std=c11','-O2','-Wall','-Wextra','-shared','-fPIC','-I',str(output),str(output/'UMP_Transcoder.c'),'-o',str(library)]
    subprocess.run(command,check=True,timeout=60)
    result=dict(status='COMPILED_TRANSCODER_ONLY',source_blobs=PINS,library=library.name,library_sha256=hashlib.sha256(library.read_bytes()).hexdigest(),compiler=subprocess.check_output(['gcc','--version'],text=True,timeout=10).splitlines()[0])
    (output/'build.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    print(json.dumps(build(args.source.resolve(),args.output.resolve()),sort_keys=True))

if __name__=='__main__': main()

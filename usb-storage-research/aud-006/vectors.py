#!/usr/bin/env python3
"""Build/check independent synthetic FAT32 controls from the two pinned AUD-005 images."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

BLOCK=512
A="830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707"
B="6e36b9fe6f0759881f3448840a54e3bbba9abf31a10cbc3d9a9ed5ed2cbd8e23"
SIZE=34603008
EOC=0xfffffff


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(cond, message):
    if not cond:
        raise ValueError(message)


def u(raw,p,n):
    return int.from_bytes(raw[p:p+n],"little")


def positions(raw):
    reserved,fatsz=u(raw,14,2),u(raw,36,4)
    return reserved*BLOCK,(reserved+fatsz)*BLOCK,(reserved+2*fatsz)*BLOCK


def sector(b, first, cluster):
    i=first+(cluster-2)*BLOCK
    return memoryview(b)[i:i+BLOCK]


def set_fat(buf, copy, cluster, value):
    struct.pack_into("<I",buf,copy+4*cluster,value)


def file_location(raw, root, name):
    hits=[k for k in range(root,root+BLOCK,32)
          if raw[k:k+11]==name and raw[k+11]==0x21]
    need(len(hits)==1,"ROOT_ENTRY")
    return hits[0]


def validate(raw):
    f1,f2,root=positions(raw)
    need(len(raw)==SIZE and raw[510:512]==b'\x55\xaa',"BPB")
    need(raw[f1:f2]==raw[f2:root],"FAT_MIRROR")
    ent=file_location(raw,root,b"TONEB   WAV")
    size=u(raw,ent+28,4)
    c=u(raw,ent+26,2)+(u(raw,ent+20,2)<<16)
    seen=set()
    out=[]
    while c<0xffffff8:
        need(c not in seen,"FAT_CYCLE")
        need(c!=0xffffff7,"FAT_BAD_CLUSTER")
        need(2<=c<(len(raw)-root)//BLOCK+2,"FAT_OUT_OF_RANGE")
        seen.add(c)
        need(len(seen)<=(size+BLOCK-1)//BLOCK,"FAT_OVERRUN")
        out.append(bytes(sector(raw,root,c)))
        c=u(raw,f1+4*c,4)&0xfffffff
    need(len(out)==(size+BLOCK-1)//BLOCK,"FAT_TRUNCATED")
    wav=b"".join(out)[:size]
    need(wav[:4]==b"RIFF" and wav[8:12]==b"WAVE" and u(wav,4,4)+8==size,"WAV_HEADER")
    return sha(wav)


def cases(a,b):
    f1,f2,root=positions(a)
    for name,value,expected in [
        ("FAT-MIRROR",EOC,"FAT_MIRROR"),
        ("FAT-CYCLE",103,"FAT_CYCLE"),
        ("FAT-TRUNC",EOC,"FAT_TRUNCATED"),
        ("FAT-BAD",0xffffff7,"FAT_BAD_CLUSTER"),
        ("FAT-RANGE",67583,"FAT_OUT_OF_RANGE"),
    ]:
        out=bytearray(a)
        for copy in (f1,) if name=="FAT-MIRROR" else (f1,f2):
            set_fat(out,copy,47,value)
        yield name,out,expected
    out=bytearray(a)
    pos=root+(47-2)*BLOCK+11
    out[pos]^=1
    yield "WAV-MUTATED",out,"PAYLOAD_MISMATCH"
    # Same capacity, volume serial, FAT geometry and names; different cluster chain and bytes.
    out=bytearray(b)
    orig=(103,47,211)
    moved=(59,307,23)
    for source,dest in zip(orig,moved):
        sector(out,root,dest)[:]=sector(b,root,source)
        sector(out,root,source)[:]=bytes(BLOCK)
    for copy in (f1,f2):
        for c in orig:
            set_fat(out,copy,c,0)
        for c,next_c in zip(moved,(*moved[1:],EOC)):
            set_fat(out,copy,c,next_c)
    ent=file_location(out,root,b"TONEB   WAV")
    struct.pack_into("<H",out,ent+26,moved[0])
    out[67:71]=a[67:71]
    out[6*BLOCK+67:6*BLOCK+71]=a[67:71]
    yield "MEDIA-B-MOVED",out,"MATCH_B_WAV"


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("aud005",type=Path)
    cli.add_argument("out",type=Path)
    arg=cli.parse_args()
    a,b=[(arg.aud005/("AUD005-"+n+".img")).read_bytes() for n in "AB"]
    need(len(a)==len(b)==SIZE and sha(a)==A and sha(b)==B,"AUD005_PIN")
    a_pin,b_pin=validate(a),validate(b)
    need(a_pin!=b_pin,"SEPARATE_PAYLOAD")
    arg.out.mkdir(exist_ok=False)
    results=[]
    for name,raw,expect in cases(a,b):
        try:
            digest=validate(raw)
        except ValueError as exc:
            observed=str(exc)
        else:
            observed="MATCH_B_WAV" if digest==b_pin else "PAYLOAD_MISMATCH" if digest!=a_pin else "MATCH_A_WAV"
        need(observed==expect,name+" "+observed)
        (arg.out/(name+".img")).write_bytes(raw)
        results.append({"case":name,"media_sha256":sha(raw),"bytes":len(raw),"oracle":observed})
        print(name,observed)
    need(sha(a)==A and sha(b)==B,"BASE_CHANGED")
    (arg.out/"vectors.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()

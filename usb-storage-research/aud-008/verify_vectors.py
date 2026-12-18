#!/usr/bin/env python3
"""Verify AUD-008 sector vectors and two rejected projected views. No F04 import."""
import base64
import hashlib
import json
import sys
from pathlib import Path


def n(blob, off, size=4):
    return int.from_bytes(blob[off:off+size], "little")


def h(blob):
    return hashlib.sha256(blob).hexdigest()


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_view(img, v):
    s, spc, first, copies, size = n(img,11,2), img[13], n(img,14,2), img[16], n(img,36)
    need((s, spc, copies) == (512, 1, 2), "geometry")
    start = first + size*copies
    f0, f1 = (memoryview(img)[s*(first+size*i):s*(first+size*(i+1))] for i in range(copies))
    need(f0 == f1, "FAT2")
    fs, fs2 = n(img,48,2), n(img,48,2)+n(img,50,2)
    need(img[s*fs:s*(fs+1)] == img[s*fs2:s*(fs2+1)], "FSInfo")
    max_c = n(img,32)-start+1
    free = sum((n(f0,c*4) & 0x0FFFFFFF)==0 for c in range(2,max_c+1))
    hint = n(img,s*fs+492)
    need(n(img,s*fs+488)==free and 2<=hint<=max_c and n(f0,hint*4)==0, "free/hint")
    root = s*(start+n(img,44)-2)
    entries = [img[root+j:root+j+32] for j in range(0,s,32)]
    hits = [e for e in entries if e[:11] == b"TONEB   WAV"]
    need(len(hits)==1, "root name")
    e = hits[0]
    c = n(e,26,2)+(n(e,20,2)<<16)
    chain, data = [], bytearray()
    while 2<=c<=max_c and c not in chain and len(chain)<4:
        chain.append(c)
        at=s*(start+c-2)
        data+=img[at:at+s]
        c=n(f0,4*c)&0x0FFFFFFF
    count=n(e,28)
    need(c>=0x0FFFFFF8 and chain==v["new_chain"] and (len(chain)-1)*s<count<=len(chain)*s, "chain")
    need(h(data[:count])==v["expected_toneb_wav_sha256"] and h(data[44:count])==v["expected_toneb_pcm_sha256"], "WAV")


def main():
    directory = Path(sys.argv[1])
    v = json.loads(Path(sys.argv[2]).read_text())
    path = directory / "AUD005-A.img"
    need(path.is_file() and not path.is_symlink() and path.stat().st_size==34603008, "fixture only")
    a=path.read_bytes()
    need(h(a)==v["base_sha256"]=="830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707", "base")
    d=bytearray(a)
    seen=set()
    for item in v["commands"]:
        lba=item["lba"]
        need(type(lba) is int and lba not in seen and 0<=lba<len(a)//512, "LBA")
        seen.add(lba)
        at=lba*512
        chunk=base64.b64decode(item["after_base64"], validate=True)
        need(len(chunk)==512 and h(chunk)==item["after_sha256"] and h(a[at:at+512])==item["before_sha256"], "sector pin")
        d[at:at+512]=chunk
    need(len(seen)==14 and h(d)==v["expected_committed_view_sha256"], "projection")
    read_view(d,v)
    print("POSITIVE: 14/14 sector pins; mirrored FAT/FSInfo, free count, chain and WAV/PCM")
    for item,expected in zip(v["negative_overlays"],("FAT2","FSInfo"),strict=True):
        at=item["omit_lba"]*512
        c=bytearray(d)
        c[at:at+512]=a[at:at+512]
        need(h(c)==item["rejected_view_sha256"], "negative SHA")
        try:
            read_view(c,v)
        except ValueError as ex:
            need(str(ex)==expected, "wrong rejection")
            print(item["id"]+": rejected: "+expected)
        else:
            raise ValueError("unexpected valid view")
    need(h(path.read_bytes())==v["base_sha256"], "original changed")
    print("BASE: upstream synthetic image unchanged; F04 NOT_EXECUTED")


if __name__=="__main__":
    main()

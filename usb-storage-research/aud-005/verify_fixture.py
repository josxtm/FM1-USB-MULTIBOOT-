#!/usr/bin/env python3
"""Independent on-disk readback for the fixed AUD-005 synthetic corpus."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import wave


def require(condition, label):
    if not condition:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def number(data, offset, width):
    return int.from_bytes(data[offset:offset+width], "little")


def check_image(raw, row):
    sec = number(raw, 11, 2)
    require(sec == 512 and raw[510:512] == bytes((85, 170)), "boot signature")
    spc, reserved, fats = raw[13], number(raw, 14, 2), raw[16]
    total, fatsz, root = (number(raw, p, 4) for p in (32,36,44))
    data = reserved + fats * fatsz
    groups = (total-data)//spc if spc else 0
    require(spc==1 and fats==2 and reserved>=8 and 65525<=groups<fatsz*128-1 and len(raw)==total*sec,
            "FAT32 geometry")
    require(number(raw, 67, 4)==int(row["volume_id"],16) and total==row["media_total_sectors"], "media identity")
    sector = lambda n: raw[n*sec:(n+1)*sec]
    fi,bk=number(raw,48,2),number(raw,50,2)
    require(bk+fi<reserved and sector(0)==sector(bk) and sector(fi)==sector(bk+fi), "boot/FSInfo backup")
    require([number(sector(fi),p,4) for p in (0,484,508)]==[0x41615252,0x61417272,0xaa550000], "FSInfo")
    f1=raw[reserved*sec:(reserved+fatsz)*sec]
    f2=raw[(reserved+fatsz)*sec:data*sec]
    require(f1==f2, "FAT mirror")
    require(number(sector(fi),488,4)==sum(number(f1,c*4,4)==0 for c in range(2,groups+2)), "free count")
    entries={}
    root_lba=data+(root-2)*spc
    require(root_lba==row["root_lba"] and number(f1,4*root,4)>=0xffffff8, "one-cluster root")
    directory=sector(root_lba)
    for k in range(0,len(directory),32):
        ent=directory[k:k+32]
        if not ent[0]:
            break
        if ent[11]&8:
            continue
        name=ent[:8].decode("ascii").rstrip()+"."+ent[8:11].decode("ascii").rstrip()
        require(name not in entries and ent[11]==0x21, "root entry")
        entries[name]=(number(ent,26,2)+(number(ent,20,2)<<16), number(ent,28,4))
    require(set(entries)=={p["name"] for p in row["files"]}, "directory inventory")
    allocated={root}
    for ref in row["files"]:
        cluster,size=entries[ref["name"]]
        chain=[]
        while cluster<0xffffff8:
            require(2<=cluster<groups+2 and cluster not in allocated, "bad FAT chain")
            allocated.add(cluster);chain.append(cluster)
            cluster=number(f1,cluster*4,4)&0xfffffff
        require(len(chain)==(size+sec-1)//sec and chain==ref["clusters"], "chain length/order")
        lbas=[data+c-2 for c in chain]
        require(lbas==ref["lbas"], "LBAs")
        sound=b"".join(sector(lba) for lba in lbas)[:size]
        require(size==ref["wav_bytes"] and sha(sound)==ref["wav_sha256"], "WAV digest")
        with wave.open(io.BytesIO(sound), "rb") as wav:
            require((wav.getnchannels(),wav.getframerate(),wav.getsampwidth(),wav.getnframes())==
                    (ref["channels"],ref["sample_rate"],2,ref["frames"]), "PCM properties")
            pcm=wav.readframes(wav.getnframes())
        require(sha(pcm)==ref["pcm_sha256"], "PCM digest")
        # Independent endpoint proof of the known signed-integer pattern.
        pos=next(i for i,x in enumerate(row["files"],1) if x["name"]==ref["name"])
        require(struct.unpack_from("<h",pcm,0)[0] == ((ord(row["variant"])-65)*1163+pos*509)%4096-2048,"PCM origin")
    require(len(raw)==row["media_bytes"] and sha(raw)==row["media_sha256"], "media digest")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("pins",type=Path)
    args=parser.parse_args()
    rows=json.loads(args.pins.read_text(encoding="utf-8"))
    require([x["variant"] for x in rows]==["A","B"],"pair order")
    require(rows[0]["media_bytes"]==rows[1]["media_bytes"],"same capacity")
    for a,b in zip(rows[0]["files"],rows[1]["files"],strict=True):
        require((a["name"],a["lbas"],a["wav_bytes"])==(b["name"],b["lbas"],b["wav_bytes"]) and
                a["wav_sha256"]!=b["wav_sha256"],"same FAT geometry, distinct payload")
    for row in rows:
        path=args.directory/("AUD005-"+row["variant"]+".img")
        raw=path.read_bytes()
        check_image(raw,row)
        print(f"{row['variant']} PASS FAT32 mirror+backup and both WAV/PCM digests")
    a=rows[0]
    raw=(args.directory/"AUD005-A.img").read_bytes()
    for where,code in [(a["files"][1]["lbas"][1]*512,"WAV digest"),((32+520)*512+103*4,"FAT mirror")]:
        bad=bytearray(raw)
        bad[where]^=1
        try:
            check_image(bad,a)
        except ValueError as exc:
            require(str(exc)==code,"wrong negative diagnostic")
            print("negative PASS:",code)
        else:
            raise ValueError("undetected mutation: "+code)
    require(sha(raw)==a["media_sha256"],"untouched base")


if __name__=="__main__":
    main()

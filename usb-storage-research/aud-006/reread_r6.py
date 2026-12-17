#!/usr/bin/env python3
"""Independent re-read of pinned R6 logs. No execution of the candidate or firmware."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import wave


def need(x,reason):
    if not x:
        raise ValueError(reason)


def sha(x):
    return hashlib.sha256(x).hexdigest()


def read(path):
    return gzip.open(path,"rt",encoding="ascii").read()


def scan(s, expected_media, meta, mode, cut, start, idx, moved):
    line=s.splitlines()
    title=line[0].split()
    need(title[:3]==[str(idx),"ABA"[idx],str(start)],"generation/start step")
    need((title[3]=="02000000")== (idx==0),"entry PC repeated")
    prev=start
    lbas=[];windows={};ready={};actual=[];tags=[];counts=[];irq=0;ep0=0
    cut_step=None;end=None;output_pos=None;lost_reads=0;late=0
    for row in line[1:]:
        tok=row.split()
        if tok[0].isdigit():
            step=int(tok[0]);need(step>=prev,"step monotonic")
            prev=step
            op,addr,hexdata=tok[2:]
            if cut_step is not None:
                need(op not in {"IRQ","RX_WINDOW","CBW"},"stale IRQ, DMA or CBW")
                if op=="R" and addr=="00011804":
                    need(int(hexdata,16)==0,"stale CON1")
                if op=="W" and addr=="00011804" and int(hexdata,16)==0x5400:
                    lost_reads+=1
            if op=="IRQ":
                need((addr,hexdata)==("00000009","0200a000"),"IRQ9 address/vector")
                irq+=1
            if op=="SETUP":
                ep0+=1
            if op=="CBW":
                buf=bytes.fromhex(hexdata)
                tag,size,flag=struct.unpack_from("<IIB",buf,4)
                need(buf[:4]==b"USBC" and (tag,size,flag)==(len(lbas)+1,512,128) and buf[15]==40,"READ CBW")
                lbas.append(int.from_bytes(buf[17:21],"big"));windows[tag]=[]
            if op=="RX_WINDOW":
                tag=len(lbas)
                buf=bytes.fromhex(hexdata);slot=windows[tag];i=len(slot)
                need(len(buf)==64 and i<9,"DMA window")
                if i==8:
                    need(struct.unpack("<4sIIB",buf[:13])==(b"USBS",tag,0,0),"CSW")
                else:
                    off=lbas[-1]*512+i*64
                    need(buf==expected_media[off:off+64],"DMA differs from block")
                    if tag<=17:
                        ready[int(addr,16)]=buf
                slot.append(1)
        elif tok[0]=="WAV":
            need(output_pos is None and int(tok[1])==len(actual),"output ordering")
            actual.append(bytes.fromhex(tok[2]))
        elif tok[0]=="FILES":
            need(len(actual)==2 and len(lbas)==17 and out_none(output_pos),"FILES")
            output_pos=int(tok[2]);need(output_pos>=prev and cut_step is None,"publish before cut")
        elif tok[0]=="CUT":
            cut_step=int(tok[1])
            need(len(lbas)==21 and output_pos is not None and cut_step>=prev and tok[2]==f"packets={cut}" and
                 len(windows[21])==cut,"cut boundary")
        elif tok[0]=="INVALID":
            end=int(tok[1]);need(cut_step is not None and end>=prev and 0<end-cut_step<256 and
                                lost_reads==16 and tok[3]=="retries=16","timeout")
        elif tok[0]=="LATE_CSW":
            need(idx==1 and ep0==5 and tok[1]=="rejected","old CSW after new enumeration")
            late+=1
        elif tok[0]=="END":
            end=int(tok[1].split("=")[1]);need(idx==2 and end>=prev,"end")
    need(len(actual)==2 and output_pos is not None and end is not None and end<100000 and ep0==5,"coverage")
    need(line[-1]==f"CONTINUITY steps={end} resets=0 sentinel=c0ffee flash=unchanged","continuity")
    need(len(lbas)==(21 if idx<2 else 17),"CBW count")
    for tag in windows:
        need(len(windows[tag])==(cut if tag==21 else 9),"packet count")
    need((mode=="poll" and irq==0) or (mode=="irq" and irq>=171),"IRQ vs polling")
    if idx==1 and moved:
        need([lbas[i] for i in (8,11,14)]==[1129,1377,1093],"moved FAT chain")
    for i,w in enumerate(actual):
        f=meta["files"][i]
        buf=b"".join(ready[0x01c00000+4096+2048*i+j] for j in range(0,len(w),64))
        need(buf[:len(w)]==w and sha(w)==f["wav_sha256"],"guest WAV / DMA")
        with wave.open(io.BytesIO(w),"rb") as h:
            need((h.getnchannels(),h.getframerate(),h.getsampwidth(),h.getnframes())==
                 (f["channels"],f["sample_rate"],2,f["frames"]),"WAV structure")
            need(sha(h.readframes(h.getnframes()))==f["pcm_sha256"],"PCM")
    need(cut_step is not None if idx<2 else cut_step is None,"cut count")
    return end,late,(end-cut_step if idx<2 else 0)


def out_none(x):
    return x is None


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("logs",type=Path);p.add_argument("base",type=Path);p.add_argument("vectors",type=Path)
    a=p.parse_args()
    base=json.loads((a.base/"fixtures.json").read_text())
    manifest={row["case"]:row for row in json.loads((a.vectors/"vectors.json").read_text())}
    images={}
    for i,phase in enumerate("AB"):
        images[phase]=(a.base/f"AUD005-{phase}.img").read_bytes()
        need(sha(images[phase])==base[i]["media_sha256"],"base bytes")
    images["M"]=(a.vectors/"MEDIA-B-MOVED.img").read_bytes()
    need(sha(images["M"])==manifest["MEDIA-B-MOVED"]["media_sha256"],"moved pin")
    total=0; elapsed=[]
    for mode in ("irq","poll"):
        for initial,moved in ((0,False),(8,False),(8,True)):
            filename=f"{mode}-{initial}"+("-moved" if moved else "")+".trace.gz"
            header,*sessions=read(a.logs/filename).split("SESSION ")
            need(len(sessions)==3 and read(a.logs/filename).count("PORT COMPUTER_UNPLUGGED->STICK")==1,"session sequence")
            start=0; lates=0
            for i,s in enumerate(sessions):
                start,late,delay=scan(s,images["AMA"[i] if moved else "ABA"[i]],base[i%2],
                                     mode,(initial,3,None)[i],start,i,moved)
                if delay: elapsed.append(delay)
                lates+=late
                total+=2
            need(lates==int(initial==8),"late CSW coverage")
            print(filename,"PASS end",start,"late_rejected",lates)
    for name in manifest:
        if name=="MEDIA-B-MOVED":
            continue
        r=read(a.logs/(name+".trace.gz"))
        if name.startswith("FAT-"):
            need("GUEST_REJECT" in r and "WAV " not in r and "FILES " not in r,"negative published output")
        else:
            match=re.search(r"^WAV 1 ([a-f0-9]+)$",r,re.M)
            need(match is not None and sha(bytes.fromhex(match[1]))!=base[0]["files"][1]["wav_sha256"],"mutated WAV")
        print(name,"PASS negative")
    need(total==36 and len(elapsed)==12 and min(elapsed)==200 and max(elapsed)==203,"summary")
    print("PASS",total,"WAV and PCM pairs;",len(elapsed),"cuts; elapsed",min(elapsed),max(elapsed))


if __name__=="__main__":
    main()

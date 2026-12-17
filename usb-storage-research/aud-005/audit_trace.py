#!/usr/bin/env python3
"""Read only published R5 traces; reconstruct payloads, not an emulator runner."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import struct
import wave
import io


def need(x, reason):
    if not x:
        raise ValueError(reason)


def sha(x):
    return hashlib.sha256(x).hexdigest()


def audit(path, mode, pins):
    step_read_sha = {}
    blocks = None
    summaries = []

    def end():
        need(len(blocks) == 12 and len(irq) == (105 if mode == "irq" else 0), "coverage")
        need(config is not None and config[4:7] == b"\x01\x01\x00" and
             config[14:17] == b"\x08\x06\x50" and config[20] == 1 and config[27] == 129, "MSC and remote endpoints")
        need(setups==['8006000100000800','0005010000000000','8006000200002000',
                     '0009010000000000','a1fe000000000100','21ff000000000000',
                     '0201000001000000','0201000081000000'],"EP0 requests")
        sectors={}
        for tag,(command,lba,requests) in blocks.items():
            n=len(requests)
            lengths=[p[2] for p in requests]
            if tag==11:
                need(command==42 and requests[0][2]==0 and n==1, "WRITE has no valid data")
                continue
            need(command==40, "READ")
            if tag==10:
                need(lba==pins[volume]["media_total_sectors"] and lengths==[13], "out of range")
            else:
                need(lengths==[64]*8+[13], "READ packet sizes")
                need([p[0] for p in requests[:7]]==[0x1c00000+tag*512+i*64 for i in range(7)] and
                     all(p[0]==0x1c00100 for p in requests[7:]), "DMA destination")
                data=b"".join(p[1] for p in requests[:8])
                if lba in sectors: need(data == sectors[lba], "recovery differs")
                sectors[lba]=data
            s,t,res,code=struct.unpack("<4sIIB",requests[-1][1][:13])
            need((s,t,res,code)==(b"USBS",tag,512 if tag==10 else 0,int(tag==10)),"CSW")
        need(stall==True, "WRITE TX stall is absent")
        hashes=[]
        root=sectors[1072]
        boot=sectors[0]
        need(boot[-2:]==b"\x55\xaa", "boot")
        fat=sectors[32]+sectors[33]
        for f in pins[volume]["files"]:
            short=f["name"].split(".")[0].ljust(8).encode()+b"WAV"
            ent,=[root[i:i+32] for i in range(0,512,32) if root[i:i+11]==short]
            cluster,size=struct.unpack_from("<HI",ent,26)
            visited=[]
            while cluster<0xffffff8:
                need(len(visited)<len(f["lbas"]), "FAT loop")
                visited.append(cluster)
                cluster=struct.unpack_from("<I",fat,cluster*4)[0]&0xfffffff
            need(visited==f["clusters"] and size==f["wav_bytes"],"FAT chain")
            wav=b"".join(sectors[1072+c-2] for c in visited)[:size]
            with wave.open(io.BytesIO(wav),"rb") as w:
                need((w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==
                     (f["channels"],2,44100,f["frames"]),"WAV descriptor")
                pcm=w.readframes(w.getnframes())
            need(sha(wav)==f["wav_sha256"] and sha(pcm)==f["pcm_sha256"],"WAV and PCM")
            hashes.append(sha(wav))
        due=sum(len(v[2]) for v in blocks.values())
        need(due==92,"RX coverage")
        if volume in step_read_sha: need(hashes==step_read_sha[volume],"return to A")
        step_read_sha[volume]=hashes
        summaries.append((volume,len(irq),due,len(sectors),hashes))

    for line in gzip.open(path,"rt",encoding="ascii"):
        parts=line.split()
        if parts[0]=="SESSION":
            need(int(parts[1])==len(summaries),"session sequence")
            volume=parts[2]
            blocks={};irq=[];config=None;setups=[];stall=False;pending=None;tag=None;req=None;ep=0
        elif parts[0]=="steps":
            need(0<int(parts[1])<20000 and pending is None and req is None,"bounded completion")
            end()
        else:
            _,pc,op,address,text=parts
            address=int(address,16)
            if op=="IRQ":
                need(address==9 and int(text,16)==0x0200a000,"IRQ vector")
                irq.append(pc)
            elif op=="SETUP": setups.append(text)
            elif op=="EP0":
                if text.startswith("09022000"):config=bytes.fromhex(text)
            elif op=="CBW":
                buf=bytes.fromhex(text)
                need(len(buf)==31 and buf[:4]==b"USBC","CBW")
                tag,total,flags,lun,clen=struct.unpack_from("<IIBBB",buf,4)
                command=buf[15];lba=struct.unpack_from(">I",buf,17)[0]
                need(address==0x1c00080 and tag==len(blocks)+1 and total==512 and lun==0 and clen==10 and
                     flags==(0 if command==42 else 128),"CBW fields")
                blocks[tag]=(command,lba,[])
            elif op=="RX_WINDOW":
                need(ep==2 and pending is None and tag in blocks,"local EP2")
                pending=(address,bytes.fromhex(text))
            elif address==0x11804 and op=="W":
                word=int(text,16);reg=word>>8
                if reg==14:ep=word&255
                req=(reg,ep)
            elif address==0x11804 and op=="R" and req is not None:
                reg,lep=req;val=int(text,16)&255;req=None
                if (reg,lep,tag)==(17+64,1,11): stall=(val==32)
                if (reg,lep)==(22+64,2) and pending is not None:
                    need(val in (0,13,64),"RX count")
                    blocks[tag][2].append((pending[0],pending[1],val));pending=None
    need("".join(x[0] for x in summaries)=="ABA" and step_read_sha["A"]!=step_read_sha["B"],"media recovery")
    for volume,irq,ep2,sectors,hashes in summaries:
        print(mode,volume,"irq9",irq,"EP2 requests",ep2,"unique read sectors",sectors,"WAV SHA-256",*hashes)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixtures",type=Path);p.add_argument("logs",type=Path)
    a=p.parse_args()
    pins={x["variant"]:x for x in json.loads(a.fixtures.read_text())}
    for mode in ("irq","poll"):audit(a.logs/(mode+".trace.gz"),mode,pins)

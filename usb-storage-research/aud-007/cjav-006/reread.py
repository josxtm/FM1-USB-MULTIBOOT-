#!/usr/bin/env python3
"""Read only archived CJAV-006 synthetic evidence; never invoke firmware or sandbox."""
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
import struct
import sys

def h(x): return hashlib.sha256(x).hexdigest()
def ck(v, label):
    if not v: raise ValueError(label)
def canonical(x): return json.dumps(x, sort_keys=True, separators=(",",":")).encode()
def raw(d,n): return gzip.decompress((d/"logs"/(n+".trace.gz")).read_bytes())
def bus(lines, op, addr=None):
    return [(int(t[0]),int(t[1],16),int(t[3],16),t[4]) for s in lines
            if len(t:=s.split())==5 and t[2]==op and (addr is None or int(t[3],16)==addr)]

def verify_trace(content, part, mode, disk, m):
    ls=content.decode("ascii").splitlines()
    ck(ls[0]==f"BOOT {part} RDID="+{"OLD":"856014","NEW":"B36014"}[part]+
       " PC=02000120 r0=01c7fc00 SFC=020d8000 USR=FF", "boot line")
    ck(ls[1]=="INPUT K1=1 at=400 ticks_per_step=2880", "encoder schedule")
    p=[s.split() for s in ls if s.startswith("P ")]
    ck([int(t[1]) for t in p]==list(range(len(p))), "continuous CPU0 instruction trace")
    pads=[(i,int(v,16)) for i,_,_,v in bus(ls,"W",0x51000)]
    ctr=[(i,int(v,16)) for i,_,_,v in bus(ls,"W",0x11800)][:3]
    ck(len(pads)==1 and pads[0][1]==0x630 and [v for i,v in ctr]==[5,0,0x25], "controller sequence")
    contact=bus(ls,"R",0x50004)
    writes=iter(bus(ls,"W",0x50000))
    pending=next(writes,None)
    rolling=prev=latched=0
    levels=[]
    for cycle,pc,addr,value in contact:
        while pending is not None and pending[0]<cycle:
            v=int(pending[3],16)
            if v&8 and not prev&8: rolling=((rolling<<1)|int(bool(v&16)))&65535
            if v&2 and not prev&2: latched=rolling
            prev=v
            pending=next(writes,None)
        ck(int(p[cycle][2],16)==pc and latched==(0xffff^(1<<(8+len(levels)%2))), "CPU GPIO column")
        levels.append(int(bool(int(value,16)&32)))
    st=[(a<<1)|b for a,b in zip(levels[::2],levels[1::2],strict=True)]
    ck([n for n,_ in groupby(st)]==[3,2,0,1,3], "rotation states")
    setup=bus(ls,"SETUP")
    cbw=bus(ls,"CBW")
    windows=bus(ls,"RX_WINDOW")
    ck(ctr[0][0]<contact[0][0]<=contact[-1][0]<ctr[1][0]<pads[0][0]<ctr[2][0]<setup[0][0]<cbw[0][0], "causal order")
    ck(len(setup)==5 and len(cbw)==17 and len(windows)==153, "enumeration / BOT count")
    for tag,(cycle,pc,addr,msg) in enumerate(cbw,1):
        pck=bytes.fromhex(msg)
        ck(pck[:4]==b"USBC" and struct.unpack_from("<II",pck,4)==(tag,512)
           and pck[12]==128 and pck[15]==40 and int.from_bytes(pck[22:24],"big")==1, "READ(10)")
        lba=int.from_bytes(pck[17:21],"big")
        group=windows[(tag-1)*9:tag*9]
        ck(cycle<group[0][0] and group[-1][0]<(cbw[tag][0] if tag<17 else len(p)), "BOT order")
        block=b"".join(bytes.fromhex(t[3]) for t in group[:8])
        ck(len(block)==512 and block==disk[lba*512:(lba+1)*512], "DMA bytes")
        ck(bytes.fromhex(group[8][3])[:13]==struct.pack("<4sIIB",b"USBS",tag,0,0), "CSW")
    waves=[bytes.fromhex(t[2]) for s in ls if s.startswith("WAV ") for t in [s.split()]]
    ck(len(waves)==2, "WAV count")
    for w,f in zip(waves,m,strict=True):
        expected=b"".join(disk[l*512:(l+1)*512] for l in f["lbas"])[:f["wav_bytes"]]
        ck(w==expected and h(w)==f["wav_sha256"] and h(w[44:])==f["pcm_sha256"], "WAV and PCM")
    irq=len(bus(ls,"IRQ"))
    ck((len(p),irq)==({"irq":(18438,171),"poll":(17241,0)}[mode]), "steps and IRQ")
    ck(ls[-1]==f"END steps={len(p)} irq={irq} CPU1=0 NOR=unchanged USB=unchanged","end")
    return len(p),irq,h(content),setup[0][0],ctr[2][0]

def main():
    root=Path(sys.argv[1]); media=Path(sys.argv[2]); d=root/"f03-r9"
    p=media/"AUD005-A.img"
    ck(p.is_file() and not p.is_symlink() and p.stat().st_size==34603008,"regular pinned fixture")
    disk=p.read_bytes()
    ck(h(disk)=="830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707","medium A pin")
    mf=(media/"fixtures.json").read_bytes()
    ck(h(mf)=="79335b717c8ae6e95ed3b820359ae5ccb6366a6213e722687f6f5b0a5421b157","fixture metadata")
    m=json.loads(mf)[0]["files"]
    sums=("2d6ecb21ecbbf1f37a32be9736e82d4d9326a5e1e294232e3f6e3a29cee308ff",
          "3e89c8e74410cfb912021cf16bb51318da6172fa6573e3effdfbd3df0451e9a7")
    for dir_,expected,count in zip((root/"f03-r8",d),sums,(7,29),strict=True):
        manifest=(dir_/"SHA256SUMS").read_bytes()
        ck(h(manifest)==expected,"manifest pin")
        lines=manifest.decode().splitlines()
        ck(len(lines)==count,"manifest count")
        for line in lines:
            dig,name=line.split()
            ck(h((dir_/name).read_bytes())==dig,"member "+name)
    print("36/36 manifest members; 2/2 external manifest pins")
    rows=json.loads((d/"logs/receipts.json").read_bytes())
    ck(len(rows)==4 and len({r["intent"]["attempt"] for r in rows})==4,"unique attempts")
    ck({(r["intent"]["part"],r["intent"]["mode"]) for r in rows}=={(p,m) for p in ("OLD","NEW") for m in ("irq","poll")},"profile/mode coverage")
    for row in rows:
        t=row["intent"]; part=t["part"]; mode=t["mode"]
        profile=(root/"f03-r8"/(part+".json")).read_bytes()
        admission=json.loads((d/"admission.json").read_bytes())
        ck(h(profile)==t["profile"]==admission["evidence_only"][part.lower()+"_sha256"]
           and json.loads(profile)["jedec"]==t["jedec"],"profile bytes")
        ck(t["scope"]=="SYNTHETIC_ONLY" and not t["original_execution"] and t["external_admission"] is None
           and t["worker"]==admission["evidence_only"]["synthetic_worker_sha256"]
           and t["fwsc_reference"]==admission["fwsc"]["sha256"],"scope and identity")
        ck(h(canonical(t))==row["intent_sha256"] and h(canonical(t["limits"]))==t["policy"]
           and h(canonical(t["action"]))==t["input_schedule"],"receipt digest")
        for name,dig in t["sources"].items():
            f=d/name if (d/name).is_file() else root/"f03-r8"/name
            ck(h(f.read_bytes())==dig,"receipt source "+name)
        name=part+"-"+mode
        steps,irq,dig,setup,start=verify_trace(raw(d,name),part,mode,disk,m)
        ck(dig==row["trace"] and row["medium_after"]==t["medium_before"]==h(disk)
           and row["returncode"]==0 and row["tree_empty"] is True,"reported receipt outcome")
        print(f"{name} CPU0={steps} IRQ={irq} CON0={start} EP0={setup} BOT=17/17 RX=153 WAV/PCM=2/2")
    for mode in ("irq","poll"):
        ck(raw(d,"NEW-"+mode).split(b"\n",1)[1]==raw(d,"OLD-"+mode).split(b"\n",1)[1],"equivalent post-boot synthetic traces")
    print("OLD/NEW: post-header traces identical for each mode; not profile selection for original")
    specs={"none":("0","STAY COMPUTER none"),"reverse":("0","STAY COMPUTER reverse"),
           "usb-write":("44","STOP WRITE before_dispatch USB=unchanged NOR=unchanged blocks=0"),
           "steps":("41","STOP STEP_LIMIT 100"),"core1":("43","STOP CPU1_BUDGET=0"),
           "memory":("0","DENY memory"),"fork":("0","DENY process network persistence devices neighbor no_extra_fd"),
           "spin":("137","CONTROL spin"),"wait":("WALL_STOP","CONTROL wait"),"output":("101","CONTROL output")}
    specs.update({"nor-"+op:("0",f"DENY NOR {op} before_dispatch ops=0 revision=0 NOR=unchanged") for op in ("02","06","20","d8")})
    seen=set()
    for line in (d/"logs/results.txt").read_text().splitlines():
        if not line.startswith("CONTROL "): continue
        _,name,rc,size,digest,rest=line.split(" ",5)
        ck(name not in seen and name in specs,"control identity")
        seen.add(name)
        data=raw(d,name)
        expected,marker=specs[name]
        ck(rc==expected and marker.encode() in data and rest.endswith(" TREE_EMPTY")
           and len(data)==int(size) and h(data)==digest and b"END steps=" not in data,"control "+name)
        if name in ("none","reverse"):
            ls=data.decode("ascii").splitlines()
            ck(not bus(ls,"SETUP") and not bus(ls,"CBW") and not bus(ls,"W",0x51000),"negative stayed COMPUTER")
        if name=="usb-write":
            ls=data.decode("ascii").splitlines(); cmds=bus(ls,"CBW")
            ck(len(cmds)==1 and bytes.fromhex(cmds[0][3])[15]==42 and not bus(ls,"RX_WINDOW"),"rejected WRITE without RX")
        if name=="steps":
            ck(sum(s.startswith(b"P ") for s in data.splitlines())==100,"steps limit")
        if name=="core1":
            ck(not any(s.startswith(b"P ") for s in data.splitlines()),"CPU1 guard before step")
        if name=="output": ck(len(data)==4096,"output cap")
    ck(seen==set(specs),"controls coverage")
    print("14/14 archived controls matched; TREE_EMPTY is a producer observation, not an independent host measurement")

if __name__=="__main__":
    main()

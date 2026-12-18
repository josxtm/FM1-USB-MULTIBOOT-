"""One private synthetic evidence set per invocation. No original execution mode."""
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import sys
import time
import uuid

import check
import sandbox

if not __debug__:
    raise SystemExit("verification requires assertions")

HERE=Path(__file__).resolve().parent
R8=HERE.parent/"f03-r8"
EXAMPLES=Path("target/debug/examples")
ENGINE="6aa022580b3f264b58ff60a73896436c0775c5e8"
PINS={
    "OLD":"84030cd4d7d0a256a783b56b72ea8e11b0f5f01fa23423027c51442c29485c45",
    "NEW":"b945f3fe385a3eed733732d487c33fc297b3c85100024e2f06aafcc1cee24aca",
    "lab":"40da749cd72e8390641b996df2b0528c49a3c586619caf85de7cbf33c6447f73",
    "layout":"4881d730a3c412af19043fd0b6c5f09f8334926fb072df458473d5933aa7601c",
    "FWSC":"2878b35efa4c299225530355460ca1d68fc8649bef69f03d3bc614218e3a8bfd",
    "A":"830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707",
    "fixtures":"79335b717c8ae6e95ed3b820359ae5ccb6366a6213e722687f6f5b0a5421b157",
    "irq":"f277fff451a0f10fdf19889839ff2f2da6fbd8489ed3dcbeae5ee1da65df90a0",
    "poll":"e04338a80b27d77770a08adca3e27a35d0f096693648e5d44fe273e8c750eea2"
}


def sha(data):
    return sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()


def pinned(kind,data):
    if sha(data)!=PINS.get(kind):
        raise ValueError("pin mismatch "+kind)
    return data


def profile(name,raw):
    if name not in ("OLD","NEW"):
        raise ValueError("explicit profile required")
    doc=json.loads(pinned(name,raw))
    if doc["part"]!=name or doc["jedec"]!={"OLD":"856014","NEW":"B36014"}[name]:
        raise ValueError("crossed profile")
    return doc


def static(path):
    # No path to lab from this mode. Feed only digest-checked bytes to the planner.
    if not stat.S_ISREG(os.lstat(path).st_mode):
        raise ValueError("private regular file required")
    with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as f:
        assert stat.S_ISREG(os.fstat(f.fileno()).st_mode)
        data=pinned("FWSC",f.read(915845))
    assert len(data)==915844
    binary=pinned("layout",(EXAMPLES/"layout").read_bytes())
    rc,out=sandbox.run(binary,[],data)
    assert rc==0 and out.endswith(b"STATIC_ONLY / NOT_EXECUTED\n")
    print("FWSC",sha(data),"layout",sha(binary))
    print(out.decode(),end="")
    print("TREE_EMPTY")


def reject(label,fn,*args):
    try:
        fn(*args)
    except (ValueError,AssertionError):
        print("REJECT",label)
        return
    raise RuntimeError(label)


def redeem(ticket,used):
    if ticket["scope"]!="SYNTHETIC_ONLY" or time.time_ns()>=ticket["expires_ns"]:
        raise ValueError("scope or expiry")
    if ticket["attempt"] in used:
        raise ValueError("replay")
    used.add(ticket["attempt"])


def suite():
    os.umask(0o077)
    dest=Path("evidence")
    dest.mkdir()
    diskfile=Path("media/AUD005-A.img")
    disk=pinned("A",diskfile.read_bytes())
    binary=pinned("lab",(EXAMPLES/"lab").read_bytes())
    manifest=json.loads(pinned("fixtures",Path("media/fixtures.json").read_bytes()))[0]
    assert len(disk)==manifest["media_bytes"] and sha(disk)==manifest["media_sha256"]
    profiles={k:(R8/(k+".json")).read_bytes() for k in ("OLD","NEW")}
    for name in profiles:
        profile(name,profiles[name])
        reject("crossed "+name,profile,name,profiles["NEW" if name=="OLD" else "OLD"])
    reject("unknown",profile,"UNKNOWN",profiles["OLD"])
    reject("altered worker",pinned,"lab",bytes([binary[0]^1])+binary[1:])
    reject("altered medium",pinned,"A",bytes([disk[0]^1])+disk[1:])
    reject("fake firmware",pinned,"FWSC",bytes(915844))
    used=set()
    reject("expired",redeem,dict(scope="SYNTHETIC_ONLY",expires_ns=0),used)
    reject("original",redeem,dict(scope="ORIGINAL"),used)
    runtime={n:sha((Path("/usr/lib/x86_64-linux-gnu")/n).read_bytes())
             for n in (*sandbox.LIBS,"libseccomp.so.2")}
    runtime["bwrap"]=sha(Path("/usr/bin/bwrap").read_bytes())
    runtime["python"]=sha(Path(sys.executable).read_bytes())
    common=dict(scope="SYNTHETIC_ONLY",original_execution=False,external_admission=None,
                engine=ENGINE,worker=sha(binary),fwsc_reference=PINS["FWSC"],
                medium_before=sha(disk),runtime=runtime,limits=sandbox.LIMITS,
                policy=sha(canonical(sandbox.LIMITS)),
                sources={p.name:sha(p.read_bytes()) for p in (HERE/"lab.rs",HERE/"sandbox.py",
                         HERE/"check.py",HERE/"supervise.py",R8/"boot.inc",R8/"engine.patch",
                         R8/"input.patch",R8/"layout.rs",HERE/"run.sh")})
    records=[]
    for part in profiles:
        doc=profile(part,profiles[part])
        for mode in ("irq","poll"):
            guest=pinned(mode,Path(f"crates/fm1-soc/examples/{mode}.bin").read_bytes())
            action=dict(encoder="K1",clicks=1,cycle=400*2880,initial="COMPUTER",setting="USB PORT")
            ticket=dict(**common,part=part,profile=sha(profiles[part]),jedec=doc["jedec"],
                        guest=sha(guest),mode=mode,action=action,input_schedule=sha(canonical(action)),
                        attempt=uuid.uuid4().hex,expires_ns=time.time_ns()+60_000_000_000)
            redeem(ticket,used)
            name=f"{part}-{mode}"
            with (dest/(name+".intent")).open("xb") as f:
                f.write(canonical(ticket))
            rc,raw=sandbox.run(binary,[part,mode,"run"],disk)
            assert rc==0, (rc,raw[-240:])
            result=check.verify(raw,doc,mode,disk,manifest["files"])
            assert sha(diskfile.read_bytes())==sha(disk)
            record=dict(intent=ticket,intent_sha256=sha(canonical(ticket)),trace=sha(raw),
                        medium_after=sha(disk),result=result,tree_empty=True,returncode=rc)
            records.append(record)
            print(name,sha(raw),result)
            saved=HERE/"logs"/(name+".trace.gz")
            if saved.exists():
                assert gzip.decompress(saved.read_bytes())==raw
            (dest/saved.name).write_bytes(gzip.compress(raw,mtime=0))
    reject("replay",redeem,ticket,used)
    reject("gap",check.verify,raw.replace(b"P 1 ",b"P 2 ",1),doc,mode,disk,manifest["files"])
    reject("dma",check.verify,raw.replace(b"eb58904d",b"eb58904e",1),doc,mode,disk,manifest["files"])
    (dest/"receipts.json").write_text(json.dumps(records,indent=2)+"\n")
    controls={
        "none":(0,b"STAY COMPUTER none"),"reverse":(0,b"STAY COMPUTER reverse"),
        "usb-write":(44,b"STOP WRITE before_dispatch USB=unchanged NOR=unchanged blocks=0"),
        "steps":(41,b"STOP STEP_LIMIT 100"),"core1":(43,b"STOP CPU1_BUDGET=0"),
        "memory":(0,b"DENY memory"),"fork":(0,b"DENY process network persistence devices neighbor no_extra_fd"),
        "spin":(137,b"CONTROL spin"),"wait":("WALL_STOP",b"CONTROL wait"),
        "output":(None,b"CONTROL output")}
    for op in ("02","20","d8","06"):
        controls["nor-"+op]=(0,f"DENY NOR {op} before_dispatch ops=0 revision=0 NOR=unchanged".encode())
    for case,(expected,marker) in controls.items():
        opts={"spin":{"cpu":1},"wait":{"wall":1},"output":{"output":4096}}.get(case,{})
        data=b"" if case in ("memory","fork","spin","wait","output") else disk
        rc,trace=sandbox.run(binary,["OLD","irq",case],data,**opts)
        if case=="output":
            assert rc!=0 and len(trace)==4096
        else:
            assert rc==expected,(case,rc,trace[-180:])
        assert marker in trace and b"END steps=" not in trace
        if case in ("none","reverse"):
            assert b" CBW " not in trace and b" SETUP " not in trace and b"00000630\n" not in trace
        if case=="usb-write":
            assert b" CBW " in trace and b" RX_WINDOW " not in trace
        print("CONTROL",case,rc,len(trace),sha(trace),marker.decode(),"TREE_EMPTY")
        (dest/(case+".trace.gz")).write_bytes(gzip.compress(trace,mtime=0))
    print("PASS 4/4 synthetic attempts; 14/14 runtime controls; no firmware dispatch")


if __name__=="__main__":
    if len(sys.argv)==1:
        suite()
    elif len(sys.argv)==3 and sys.argv[1]=="--static":
        static(sys.argv[2])
    else:
        raise SystemExit("suite or --static private_file")

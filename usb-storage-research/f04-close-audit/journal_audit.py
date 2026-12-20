"""Independent tests for the pinned Python transaction only; no Rust or sandbox."""
import errno, hashlib, json, os, struct, subprocess, sys, tempfile
from pathlib import Path
import worker as w

mode, path = sys.argv[1:3]
base_path = Path("inputs/media/AUD005-A.img")
base = base_path.read_bytes()
original_open = os.open

class LocalOS:
    def __getattr__(self, k):
        return getattr(os, k)
    def open(self, name, *args, **kwargs):
        return original_open(path if name == "/disk/state" else name, *args, **kwargs)

# Adapt only the journal pathname for a disposable ordinary filesystem.
w.os = LocalOS()
payload = bytearray(base[1089*512:1091*512])
for i in range(44, 558):
    payload[i] ^= 255
data = bytes(payload)
expected, _, psha = w.plan(base, {1089: data[:512], 1090: data[512:]})
cbw = struct.pack("<4sIIBBB", b"USBC", 73, 1024, 0, 0, 10) + bytes.fromhex("2a000000044100000200") + bytes(6)
assert len(cbw) == 31

def staged(s, p=psha):
    tx=s.begin(w.TX,w.sha(expected),p)
    tx.transfer("cbw",cbw)
    for i in range(0,len(data),64):
        tx.transfer("out",data[i:i+64])
    assert tx.transfer("csw")==bytes.fromhex("55534253490000000000000000")
    assert s.receipt(w.TX) is None and s.image == base
    return tx

if mode!="suite":
    try:
        with w.Slots(base,profile=w.PROFILE,create=mode=="init",crash=mode) as s:
            if mode in ("before","after","commit"):
                r=staged(s).publish()
                print(json.dumps(r,sort_keys=True))
            elif mode=="peek":
                print(json.dumps([w.sha(s.image),s.receipt(w.TX)],sort_keys=True))
            elif mode=="deny":
                raise AssertionError("second opener unexpectedly obtained the lock")
    except BlockingIOError as e:
        assert mode=="deny" and e.errno in (errno.EAGAIN,errno.EACCES)
        sys.exit(73)
    sys.exit(0)

def sub(action, wanted=0):
    p=subprocess.run([sys.executable,__file__,action,path],text=True,capture_output=True)
    assert p.returncode==wanted,(action,p.returncode,p.stderr)
    return p.stdout

def peek(view, r):
    assert json.loads(sub("peek"))==[w.sha(view),r]

Path(path).touch()
sub("init")
with w.Slots(base,profile=w.PROFILE) as s:
    sub("deny",73)
print("PASS exclusive lock: separate interpreter rejected while held")
with w.Slots(base,profile=w.PROFILE) as s:
    t=staged(s)
    t.abort()
peek(base,None)
print("PASS CSW only stages; abort leaves no receipt and unchanged current view")
with w.Slots(base,profile=w.PROFILE) as s:
    try:
        staged(s,"0"*64).publish()
    except w.Invalid as e:
        assert str(e)=="plan not approved"
    else:
        raise AssertionError("plan must be approved")
peek(base,None)
print("PASS mismatched approval leaves persistent view and receipt unchanged")
sub("before",71)
peek(base,None)
print("PASS interruption before selector retains old generation")
sub("after",72)
view, receipt=json.loads(sub("peek"))
assert view==w.sha(expected) and receipt["generation"]==1 and receipt["state"]=="COMMITTED"
print("PASS interruption after selector: matching new view and receipt recovered")
with w.Slots(base,profile=w.PROFILE) as s:
    try:
        s.begin(w.TX,w.sha(expected),psha)
    except w.Invalid:
        pass
    else:
        raise AssertionError("duplicate transaction admitted")
peek(expected,receipt)
print("PASS duplicate rejected across processes and original receipt preserved")
Path(path).unlink()
Path(path).touch()
sub("init")
assert json.loads(sub("commit")) == receipt
peek(expected,receipt)
print("PASS ordinary publication equals recovered receipt byte for byte (canonical JSON)")
assert Path(path).stat().st_size <= 2*1048576 and w.sha(base_path.read_bytes())==w.PIN
print("PASS base SHA unchanged and sample journal <= 2 MiB (not OS quota proof)")

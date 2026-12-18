"""Reconcile archived synthetic evidence, without launching the Rust worker."""
import gzip
import json
from pathlib import Path
import check
from supervise import sha, canonical, profile, pinned, PINS, ENGINE, HERE, R8
from sandbox import LIMITS

if not __debug__:
    raise SystemExit("assertions required")

logs=HERE/"logs"
disk=pinned("A",Path("media/AUD005-A.img").read_bytes())
files=json.loads(pinned("fixtures",Path("media/fixtures.json").read_bytes()))[0]["files"]
records=json.loads((logs/"receipts.json").read_bytes())
attempts=set()
seen=set()
for receipt in records:
    t=receipt["intent"]
    assert sha(canonical(t))==receipt["intent_sha256"]
    assert t["scope"]=="SYNTHETIC_ONLY" and not t["original_execution"]
    assert t["external_admission"] is None and t["attempt"] not in attempts
    attempts.add(t["attempt"])
    part,mode=t["part"],t["mode"]
    assert (part,mode) not in seen and mode in ("irq","poll") and part in ("OLD","NEW")
    seen.add((part,mode))
    doc=profile(part,(R8/(part+".json")).read_bytes())
    assert t["jedec"]==doc["jedec"] and t["profile"]==PINS[part]
    assert t["guest"]==PINS[mode] and t["fwsc_reference"]==PINS["FWSC"]
    assert t["engine"]==ENGINE and t["worker"]==PINS["lab"]
    assert t["limits"]==LIMITS and t["policy"]==sha(canonical(LIMITS))
    assert t["input_schedule"]==sha(canonical(t["action"]))
    assert t["medium_before"]==receipt["medium_after"]==sha(disk)
    for name,digest in t["sources"].items():
        assert name==Path(name).name
        source=HERE/name if (HERE/name).exists() else R8/name
        assert sha(source.read_bytes())==digest,name
    raw=gzip.decompress((logs/f"{part}-{mode}.trace.gz").read_bytes())
    assert receipt["tree_empty"] and receipt["returncode"]==0 and sha(raw)==receipt["trace"]
    assert check.verify(raw,doc,mode,disk,files)==receipt["result"]
assert len(attempts)==4
controls=set()
for line in (logs/"results.txt").read_text().splitlines():
    if not line.startswith("CONTROL "):
        continue
    _,case,rc,size,digest,*details=line.split()
    assert case==Path(case).name and details[-1]=="TREE_EMPTY"
    trace=gzip.decompress((logs/f"{case}.trace.gz").read_bytes())
    assert sha(trace)==digest and len(trace)==int(size) and b"END steps=" not in trace
    controls.add(case)
assert controls==set("none reverse usb-write steps core1 memory fork spin wait output nor-02 nor-20 nor-d8 nor-06".split())
print("PASS 4 receipt/trace pairs and 14 control hashes, offline only")

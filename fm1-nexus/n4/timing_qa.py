#!/usr/bin/env python3
"""N4-R0: scalar clock-contract diagnostics, not a transcription or import."""
from fractions import Fraction
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import types
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import nexus as n

PINS={
    "exact_time.py":"06084a76c92d167ed5092de7216ac9abe5792e3f60a117797635db3b58fd73fe",
    "clock.mjs":"eeb7b70e11f77781d7abe591b501c162121821ebf68e17bc6786de0c70002283",
    "json.mjs":"2b4807dc217da6afb2ad7b9723bcfdf832a088b97b016bc45e23d1149acb8fd2"
}
NUMBER=re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]{1,2})?\Z")
def load(sources):
    blobs={}
    for name,pin in PINS.items():
        try:raw=n.bounded_read(sources,name,n.MAX_JSON)
        except (OSError,n.Rejected) as e:raise n.Blocked("pinned timing source missing") from e
        if n.digest(raw)!=pin:raise n.Blocked("pinned timing source mismatch")
        blobs[name]=raw
    mod=types.ModuleType("nexus_exact_time")
    exec(compile(blobs["exact_time.py"],"exact_time.py","exec"),mod.__dict__)
    return mod,blobs

def case_shape(c):
    n.need(type(c) is dict and set(c)=={"frames","rate","onset","end","duration"},"scalar fields")
    n.need(type(c["frames"]) is int and 0<c["frames"]<=23040000 and
           type(c["rate"]) is int and 8000<=c["rate"]<=192000 and
           c["frames"]<=30*c["rate"],"synthetic geometry")
    for k in ("onset","end","duration"):
        v=c[k]
        if k=="duration" and v is None:continue
        n.need(type(v) is str and len(v)<=64 and NUMBER.fullmatch(v),"numeric lexeme string")
    return c

def row_text(values):
    return '{"onset":'+values[0]+',"end":'+values[1]+',"duration":'+(values[2] if values[2] is not None else "null")+'}'

def consume(blobs,requests):
    if not requests:return []
    node=shutil.which("node")
    if not node:raise n.Blocked("Node runtime missing")
    # Only the reviewed modules and fixed driver are staged in a disposable directory.
    # No shell, external command input, network or product execution.
    with tempfile.TemporaryDirectory(prefix="nexus-n4-") as tmp:
        path=Path(tmp)
        for name in ("clock.mjs","json.mjs"):(path/name).write_bytes(blobs[name])
        driver=Path(__file__).with_name("clock_driver.mjs").read_bytes()
        (path/"driver.mjs").write_bytes(driver)
        try:
            r=subprocess.run([node,str(path/"driver.mjs")],
                input=json.dumps(requests).encode(),capture_output=True,timeout=10,
                cwd=tmp,env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8"})
        except (OSError,subprocess.TimeoutExpired) as e:raise n.Blocked("consumer runtime unavailable") from e
        if r.returncode!=0 or len(r.stdout)>262144:raise n.Blocked("consumer runtime failed")
        try:return json.loads(r.stdout)
        except ValueError as e:raise n.Blocked("consumer response invalid") from e

def check_projection(c,values,observed):
    times=[Fraction(x) for x in values[:2]]
    exact=times[1]*c["rate"]==c["frames"]
    f=[(s*c["rate"]+Fraction(1,2)).__floor__() for s in times]
    residual=[s*c["rate"]-y for s,y in zip(times,f)]
    expected="FRAME_COLLAPSE" if f[0]==f[1] else "BLOCKED_ALIGNMENT"
    try:
        return (set(observed)=={"frames","exactEnd","frameErrors","status"} and
                observed["frames"]==f and observed["exactEnd"] is exact and
                [Fraction(x) for x in observed["frameErrors"]]==residual and
                observed["status"]==expected)
    except (KeyError,ValueError,TypeError,ZeroDivisionError):return False

def inspect(raw,sources):
    doc=n.decode(raw)
    n.need(type(doc) is dict and set(doc)=={"schema","classification","cases"} and
           doc["schema"]=="fm1.nexus.scalar-clock/v1" and doc["classification"]=="SYNTHETIC_CLOCK_ONLY" and
           type(doc["cases"]) is list and 1<=len(doc["cases"])<=64,"synthetic scalar schema")
    cases=[case_shape(c) for c in doc["cases"]]
    producer,blobs=load(sources)
    requests=[];out=[]
    for i,c in enumerate(cases,1):
        values=[c[k] for k in ("onset","end","duration")]
        try:times=producer.accepted_times("["+row_text(values)+"]",c["frames"],c["rate"])[0]
        except ValueError:
            out.append({"ordinal":i,"producer":"REJECTED","consumer":"NOT_EXECUTED","parity":"NOT_APPLICABLE"})
            continue
        same=all((a is None and b is None) or (a is not None and b is not None and Fraction(a)==Fraction(b))
                 for a,b in zip(values,times))
        if not same:raise n.Blocked("producer changed rational timestamp")
        out.append({"ordinal":i,"producer":"ACCEPTED_TIME_ONLY","consumer":"PENDING",
                    "lexeme_changed":any(a!=b for a,b in zip(values,times)),"rational_preserved":same})
        requests.append({"ordinal":i,"row":row_text(times),"frames":c["frames"],"rate":c["rate"]})
    observed=consume(blobs,requests)
    n.need(type(observed) is list and len(observed)==len(requests),"consumer count")
    for req,obs in zip(requests,observed):
        n.need(type(obs) is dict and obs.get("ordinal")==req["ordinal"],"consumer order")
        item=out[req["ordinal"]-1]
        times=producer.parse_rows("["+req["row"]+"]")[0]
        projection=obs.get("projection",{})
        same=check_projection(cases[req["ordinal"]-1],[times[k] for k in ("onset","end","duration")],projection)
        item.update(consumer=projection.get("status","INVALID_RESPONSE"),parity="MATCH" if same else "MISMATCH")
        if same:item["source_geometry"]=projection
    return {"case_count":len(cases),"producer_accepted":len(requests),
            "producer_rejected":len(cases)-len(requests),"parity_matches":sum(x["parity"]=="MATCH" for x in out),
            "parity_mismatches":sum(x["parity"]=="MISMATCH" for x in out),"cases":out}

def main(argv=None):
    try:
        p=n.Parser(description=__doc__);p.add_argument("--workspace",required=True)
        p.add_argument("--sources",required=True);p.add_argument("file");a=p.parse_args(argv)
        data=inspect(n.bounded_read(a.workspace,a.file,n.MAX_JSON),a.sources)
        code=2 if data["parity_mismatches"] else 0
        out={"status":"DIVERGENCE" if code else "SCALAR_DIAGNOSTIC_COMPLETE","result":data}
    except n.Blocked as e:out={"status":"BLOCKED","reason":str(e)};code=3
    except (n.Rejected,OSError,ValueError,UnicodeError,RecursionError,OverflowError,TypeError,KeyError):
        out={"status":"REJECTED","reason":"invalid scalar diagnostic or inaccessible input"};code=2
    out.update(schema="fm1.nexus.scalar-result/v1",version="0.4.0-dev",
               scope="SYNTHETIC_CLOCK_ONLY",archive_validation="NOT_EXECUTED",
               admission="NOT_GRANTED",rp05="BLOCKED_CONDITIONS",confidence=None,
               recognizer_selection="BLOCKED_FOR_SELECTION",media_processing="NOT_EXECUTED")
    print(json.dumps(out,sort_keys=True,ensure_ascii=True,allow_nan=False));return code
if __name__=="__main__":raise SystemExit(main())

#!/usr/bin/env python3
"""Synthetic CPU and scheduler benchmark; never opens ALSA or sends MIDI."""
import argparse
import json
import math
import platform
import resource
import statistics
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from midi_engine import Clock,Engine
from recovery import sleep_interval
from test_optimization import ReferenceClock,ReferenceEngine,full_routes

def percentile(values,q):
    return sorted(values)[max(0,math.ceil(len(values)*q)-1)]

def clock_work(cls,n):
    c=cls(137);c.start(0)
    for i in range(n):
        c.poll(c.deadline()-1)
        c.poll(c.deadline())
    return c.index,c.skipped,c.deadline()

def route_work(cls,n):
    e=cls(full_routes())
    count=0;checksum=0
    for i in range(n):
        out=e.receive("minilab",(0x90|(i&15),i&127,100))
        count+=len(out)
        checksum+=sum(m[0]+m[1]+m[2] for _,m in out)
    return count,checksum

def compare(work,reference,candidate,n,repeats):
    baseline=[];optimized=[]
    expected=work(reference,n)
    assert work(candidate,n)==expected
    for i in range(repeats):
        order=((reference,baseline),(candidate,optimized))
        if i%2:order=order[::-1]
        for cls,bucket in order:
            start=time.process_time_ns()
            result=work(cls,n)
            bucket.append(time.process_time_ns()-start)
            assert result==expected
    a,b=statistics.median(baseline),statistics.median(optimized)
    return {"iterations":n,"repeats":repeats,"reference_cpu_ns":baseline,
            "candidate_cpu_ns":optimized,"reference_median_ms":a/1e6,
            "candidate_median_ms":b/1e6,"speedup":a/b,"equal_result":True,
            "result":expected}

def scheduler(bpm,seconds,adaptive=False):
    c=Clock(bpm)
    start=time.monotonic_ns();cpu=time.process_time_ns()
    c.start(start)
    lateness=[]
    while time.monotonic_ns()-start<seconds*1e9:
        now=time.monotonic_ns()
        if c.poll(now):
            intended=c.origin+c._offset(c.index-1)
            lateness.append(max(0,now-intended))
        time.sleep(sleep_interval('ready',c.deadline(),time.monotonic_ns()) if adaptive else .001)
    elapsed=time.monotonic_ns()-start
    return {"bpm":bpm,"policy":"deadline-aware" if adaptive else "fixed-1ms","elapsed_ms":elapsed/1e6,"ticks":len(lateness),
            "skipped":c.skipped,"p50_lateness_ms":percentile(lateness,.50)/1e6,
            "p95_lateness_ms":percentile(lateness,.95)/1e6,
            "max_lateness_ms":max(lateness)/1e6,
            "process_cpu_percent":100*(time.process_time_ns()-cpu)/elapsed}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--iterations",type=int,default=20000)
    p.add_argument("--repeats",type=int,default=5)
    p.add_argument("--scheduler-seconds",type=float,default=3)
    args=p.parse_args()
    if not 1000<=args.iterations<=200000 or not 3<=args.repeats<=9 or not 1<=args.scheduler_seconds<=30:
        p.error("benchmark parameters outside bounded range")
    report={"schema":1,"scope":"synthetic-core-and-scheduler-no-midi-io",
        "platform":platform.platform(),"machine":platform.machine(),
        "python":platform.python_version(),"reference":"R19 algorithms",
        "clock":compare(clock_work,ReferenceClock,Clock,args.iterations,args.repeats),
        "routes":compare(route_work,ReferenceEngine,Engine,args.iterations,args.repeats),
        "scheduler":[scheduler(bpm,args.scheduler_seconds,adaptive) for bpm in (125,240) for adaptive in (False,True)],
        "peak_process_rss_kib_linux":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "limits":"Not device latency, USB loss, full-service CPU/RAM, or hardware certification. No performance threshold gates CI."}
    raw=json.dumps(report,indent=2,allow_nan=False)+"\n"
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open("x") as f:f.write(raw)
    print(raw)
if __name__=="__main__":main()

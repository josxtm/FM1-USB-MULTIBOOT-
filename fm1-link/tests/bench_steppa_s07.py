"""Reproducible offline S07 benchmark. Only a counting sink, no MIDI I/O."""
import json
from pathlib import Path
import platform
import resource
import statistics
import time

from alsa_bridge import Session
from midi_engine import load_profile

ROOT=Path(__file__).resolve().parents[1]
ROUNDS=20_000
REPEATS=5

def measure(profile, bpm):
    counts={}
    def emit(role,msg):
        key=(role,msg[0])
        counts[key]=counts.get(key,0)+1
    s=Session(*load_profile(dict(profile,bpm=bpm)),emit)
    s.start(0)
    # Exact virtual deadlines. This measures compute cost, not USB jitter.
    wall=time.perf_counter_ns()
    cpu=time.process_time_ns()
    for i in range(ROUNDS):
        now=s.clock.deadline()
        note=36+(i%48)
        s.receive("minilab",(0x90,note,96),now)
        s.receive("minilab",(0x80,note,0),now)
        s.receive("minilab",(0x99,36,90),now)
        s.receive("minilab",(0x89,36,0),now)
        s.receive("fm1_b",(0xF8,),now)
        s.tick(now)
    cpu=(time.process_time_ns()-cpu)/1e6
    wall=(time.perf_counter_ns()-wall)/1e6
    expected={("fm1_a",0xFA):1,("fm1_b",0xFA):1,
              **{("fm1_a",st):ROUNDS for st in (0x90,0x80,0x99,0x89,0xF8)},
              ("fm1_b",0xF8):ROUNDS}
    if counts!=expected or s.clock.skipped or s.received!=5*ROUNDS:
        raise RuntimeError("workload oracle mismatch")
    return wall,cpu,s.sent

def main():
    profile=json.loads((ROOT/"profiles/steppa-normal.example.json").read_text())
    legacy={k:v for k,v in profile.items() if k!="steppa"}
    data={"scope":"software_simulated_destinations","physical_tx":0,
          "python":platform.python_version(),"architecture":platform.machine(),
          "workload":{"ticks":ROUNDS,"repeats":REPEATS,"input_messages":5*ROUNDS},"rows":[]}
    for bpm in (40,125,240):
        for name,p in (("legacy",legacy),("steppa",profile)):
            results=[measure(p,bpm) for _ in range(REPEATS)]
            data["rows"].append(dict(profile=name,bpm=bpm,
                wall_ms_median=statistics.median(r[0] for r in results),
                cpu_ms_median=statistics.median(r[1] for r in results),
                messages_per_repeat=results[0][2],skipped_ticks=0))
    data["peak_rss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(data,indent=2,sort_keys=True))

if __name__=="__main__":
    main()

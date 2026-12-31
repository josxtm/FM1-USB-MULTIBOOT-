"""Combine additive counters and report the spread, never average quantiles."""
from pathlib import Path
import statistics
from collections import defaultdict

root=Path("evidence/v3")
rows=defaultdict(list)
for filename in ("linux-1000.log","linux-1001.log","recheck.log"):
    seen=set()
    for line in (root/filename).read_text().splitlines():
        rt,*fields=line.split()
        if rt not in ("WAMR","Wasmi"):
            continue
        d={k:float(v) for k,v in (f.split("=") for f in fields)}
        key=int(d["tracks"]),rt
        assert d["frames"]==256 and d["voices"]==16*key[0] and d["peak"]>0
        assert key not in seen
        seen.add(key)
        rows[key].append(d)
    assert len(seen)==8
print("tracks,runtime,blocks,late,late_pct,median_of_p50_us,p99_min_us,p99_max_us,worst_us")
for (n,rt),r in sorted(rows.items()):
    count=int(sum(x["blocks"] for x in r))
    late=int(sum(x["late"] for x in r))
    p99=[x["p99_us"] for x in r]
    print(n,rt,count,late,round(100*late/count,3),statistics.median(x["p50_us"] for x in r),
          min(p99),max(p99),max(x["max_us"] for x in r),sep=",")

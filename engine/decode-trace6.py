#!/usr/bin/env python3
"""Read only local FLC6 traces or Android benchmark ZIP; export CSV and gap correlation.
Never infer causation or actual voices. No audio or external services.
"""
import argparse,bisect,csv,io,json,struct,zipfile
from pathlib import Path
NA=0xffffffff
PROD=["block_id","begin_us","event_end_us","render_end_us","commit_us","cycle_us","wait_requested_us","wait_actual_us","profile_us","query_us","after_aux_us","depth_before_frames","depth_after_frames","valid_consumed","gap_epoch","events","gates","dispatch_us","barrier_us","mix_us"]+[f"lane{i}_{x}_us" for i in range(8) for x in ("event","render","wake")]+["policy","workload","previous_trace_us","callback_frames"]
CALL=["callback_id","begin_us","end_us","requested","valid","missing","depth_before","depth_after","first_block","last_block","offset_before","offset_after","cumulative_valid","gap_epoch","flags"]
def parse(data):
    if len(data)<40:raise ValueError("short trace")
    magic,version,kind,fields,count,seen,dropped,stride,pre,post=struct.unpack_from("<10I",data)
    columns=PROD if kind==1 else CALL if kind==2 else []
    if magic!=0x36434c46 or version!=1 or fields!=len(columns) or count>16384 or seen<count or len(data)!=40+count*fields*4:raise ValueError("invalid trace")
    rows=[dict(zip(columns,x)) for x in struct.iter_unpack("<"+"I"*fields,data[40:])]
    key=columns[0];rows.sort(key=lambda r:r[key])
    if len({r[key] for r in rows})!=count:raise ValueError("duplicate IDs")
    return {"kind":kind,"records":count,"seen":seen,"dropped":dropped,"stride":stride,"pre":pre,"post":post},rows
def correlate(producer,callbacks):
    # nearest OBSERVED commits, not necessarily actual adjacent if samples dropped
    p=sorted(producer,key=lambda x:x["commit_us"]);times=[x["commit_us"] for x in p]
    results=[]
    for c in callbacks:
        if not c["missing"]:continue
        ix=bisect.bisect_right(times,c["begin_us"]);nx=bisect.bisect_left(times,c["end_us"])
        prev=p[ix-1] if ix else {};nxt=p[nx] if nx<len(p) else {}
        results.append({"callback_id":c["callback_id"],"gap_epoch":c["gap_epoch"],"begin_us":c["begin_us"],"missing":c["missing"],"depth_before":c["depth_before"],"last_block_consumed":c["last_block"],"stop_phase":bool(c["flags"]&2),"observed_prev_block":prev.get("block_id",NA),"observed_prev_commit_us":prev.get("commit_us",NA),"observed_next_block":nxt.get("block_id",NA),"observed_next_commit_us":nxt.get("commit_us",NA),"next_cycle_us":nxt.get("cycle_us",NA),"next_wait_actual_us":nxt.get("wait_actual_us",NA),"next_profile_us":nxt.get("profile_us",NA),"next_query_us":nxt.get("query_us",NA),"next_barrier_us":nxt.get("barrier_us",NA),"note":"observed correlation; not causal; sampling/truncation possible"})
    return results
def write_csv(path,columns,rows):
    with open(path,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=columns);w.writeheader()
        for r in rows:w.writerow({k:("N/D" if v==NA else v) for k,v in r.items()})
def main():
    p=argparse.ArgumentParser();p.add_argument("input",nargs="+");p.add_argument("--out",required=True);a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    sources={}
    for s in a.input:
        if zipfile.is_zipfile(s):
            with zipfile.ZipFile(s) as z:
                for n in z.namelist():
                    if n.startswith("trace/") and n.endswith(".f6trace"):
                        if Path(n).name in sources:raise ValueError("duplicate trace names")
                        sources[Path(n).name]=z.read(n)
        else:sources[Path(s).name]=Path(s).read_bytes()
    groups={};meta=[]
    for name,data in sources.items():
        h,rows=parse(data);meta.append({"file":name,**h});group=name.rsplit("-",1)[0];groups.setdefault(group,{})[h["kind"]]=rows
        write_csv(out/(name+".csv"),PROD if h["kind"]==1 else CALL,rows)
    for group,g in groups.items():
        if 1 in g and 2 in g:
            rows=correlate(g[1],g[2]);print(f"{group}: {len(rows)} observed gap callbacks; producer records={len(g[1])} callback records={len(g[2])}")
            if rows:write_csv(out/(group+"-episodes.csv"),list(rows[0]),rows)
    (out/"metadata.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
if __name__=="__main__":main()

#!/usr/bin/env python3
"""Read-only projection of the two exact canonical FM1 inventories, not a scheduler."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import nexus as n
SOURCE="4723660deea399a58a010f844fc499abb5aceaad"
PINS={"FM1-UNIVERSE.json":"fe89563816ed30583b1e8023b5d0a5d3df01ebf66e5af8c2941ba0965800ec72",
      "PROJECTS.json":"6e7c1dd0a6c6545519671146e1b2d2c2b859dd635a152dec128a09b8fac4cb71"}
# NEXUS candidate adapter groups, not registry edges, agent assignments or permission grants.
ADAPTERS=[
 {"id":"N1","scope":"local planning and existing WASM receipt re-read; HTML/WAV metadata",
  "related_nodes":["emulator-qa"],"external_references":[],"state":"LOCAL_CANDIDATE","live":"NOT_ADMITTED"},
 {"id":"N2-R0","scope":"pinned historical E05/E06 public summaries",
  "related_nodes":["emulator-qa"],"external_references":[],"state":"HISTORICAL_ONLY","live":"BLOCKED_E05"},
 {"id":"N3-R0","scope":"static single-HTML/ZIP guide structure QA",
  "related_nodes":["practice","firmware-lab","td3-practice"],"external_references":[],"state":"STATIC_ONLY","live":"NOT_CERTIFIED"},
 {"id":"N4-R0","scope":"synthetic scalar timing diagnostics; no archive import",
  "related_nodes":["music-analyzer"],"external_references":["josxtm/SEQTIK-ANDROID#61"],"state":"SYNTHETIC_ONLY","live":"BLOCKED_RP05"},
 {"id":"N5-R0","scope":"fixed documented topology and discovery index",
  "related_nodes":[],"external_references":[],"state":"DESCRIPTIVE_ONLY","live":"NOT_ADMITTED"}
]
def read(work):
    docs=[]
    for name,pin in PINS.items():
        try:raw=n.bounded_read(work,name,n.MAX_JSON)
        except (n.Rejected,OSError) as exc:raise n.Blocked("canonical inventory missing or inaccessible") from exc
        if n.digest(raw)!=pin:raise n.Blocked("canonical inventory snapshot changed; require review")
        docs.append(n.decode(raw))
    u,p=docs
    n.need(u["revision"]==p["universe"]["revision"]=="1.8.0" and u["authority"]=="descriptive_only","inventory mismatch")
    nodes={x["id"]:x for x in u["nodes"]};pr={x["id"]:x for x in p["projects"]}
    n.need(len(nodes)==len(u["nodes"]) and len(pr)==len(p["projects"]),"duplicate identity")
    n.need(all(x["project_id"] in pr or x["project_id"] is None for x in nodes.values()),"project mapping")
    n.need(all(x["source"] in nodes and x["target"] in nodes for x in u["edges"]),"edge mapping")
    n.need(len({x["id"] for x in u["edges"]})==len(u["edges"]),"duplicate edge")
    return u,p,nodes,pr

def project_node(x,p):
    return {"id":x["id"],"name":x["name"],"kind":x["kind"],"parent":x["parent"],
            "scope":x["scope"],"source":x["source"],"project_id":x["project_id"],
            "project":p.get(x["project_id"]),"auto_resolved_reference":x["auto_resolved_reference"],
            "runtime_status":"UNKNOWN","execution_permission":"NOT_GRANTED"}

def main(argv=None):
    try:
        p=n.Parser(description=__doc__);p.add_argument("--workspace",required=True)
        s=p.add_subparsers(dest="action",required=True,parser_class=n.Parser)
        for key in ("summary","nodes","capabilities"):s.add_parser(key)
        for key in ("node","connections"):s.add_parser(key).add_argument("id")
        a=p.parse_args(argv);u,pr,nodes,projects=read(a.workspace)
        if a.action=="summary":
            data={"node_count":len(nodes),"project_count":len(projects),"edge_count":len(u["edges"]),
                  "edges_transport_verified":sum(x["transport_verified"] is True for x in u["edges"]),
                  "revision":u["revision"],"review_date":u["review_date"],
                  "verified_current_schedule":False}
        elif a.action=="nodes":
            data={"nodes":[project_node(x,projects) for x in nodes.values()]}
        elif a.action=="capabilities":data={"proposed_adapters":ADAPTERS}
        else:
            n.need(a.id in nodes,"unknown node")
            if a.action=="node":data={"node":project_node(nodes[a.id],projects)}
            else:data={"id":a.id,"connections":[x for x in u["edges"] if a.id in (x["source"],x["target"])]}
        out={"status":"SNAPSHOT_MATCHED","result":data};code=0
    except n.Blocked as e:out={"status":"BLOCKED","reason":str(e)};code=3
    except (n.Rejected,OSError,ValueError,TypeError,KeyError,RecursionError):out={"status":"REJECTED","reason":"invalid catalog query or input"};code=2
    out.update(schema="fm1.nexus.catalog/v1",version="0.5.0-dev",
               source_commit=SOURCE,source_pins=PINS,authority="DESCRIPTIVE_ONLY",
               live_status="UNKNOWN",execution_permission="NOT_GRANTED",cho_registration="NOT_CHANGED")
    print(json.dumps(out,ensure_ascii=True,sort_keys=True,allow_nan=False));return code
if __name__=="__main__":raise SystemExit(main())

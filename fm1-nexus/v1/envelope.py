#!/usr/bin/env python3
"""Proposed v1 metadata envelope for five existing NEXUS output schemas.

It does not run a backend, authenticate evidence or authorize any operation.
"""
import json
import math
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import nexus as n
# Existing source output identities only. New versions require explicit review.
ADAPTERS={
 "fm1.nexus.result/v1":("core","0.1.0",{"OK","DECLARED_NOT_EXECUTED","PLANNED_NOT_EXECUTED","RECEIPT_VERIFIED","INSPECTED","REJECTED","BLOCKED"}),
 "fm1.nexus.history/v1":("history","0.2.0-dev",{"HISTORICAL_SNAPSHOT_MATCHED","REJECTED","BLOCKED"}),
 "fm1.nexus.guide-qa/v1":("guide","0.3.0-dev",{"STATIC_INSPECTED","REJECTED","BLOCKED"}),
 "fm1.nexus.scalar-result/v1":("timing","0.4.0-dev",{"SCALAR_DIAGNOSTIC_COMPLETE","DIVERGENCE","REJECTED","BLOCKED"}),
 "fm1.nexus.catalog/v1":("catalog","0.5.0-dev",{"SNAPSHOT_MATCHED","REJECTED","BLOCKED"}),
}
def budget(obj):
    stack=[(obj,0)];remaining=100000
    while stack:
        x,depth=stack.pop()
        remaining-=1
        n.need(remaining>=0 and depth<=32,"metadata input complexity")
        if type(x) is dict:
            stack.extend((v,depth+1) for v in x.values())
        elif type(x) is list:stack.extend((v,depth+1) for v in x)
        elif type(x) is float:n.need(math.isfinite(x),"nonfinite metadata value")
def inspect(raw):
    obj=n.decode(raw)
    n.need(type(obj) is dict,"object required")
    budget(obj)
    schema=obj.get("schema")
    n.need(type(schema) is str,"schema required")
    if schema not in ADAPTERS:raise n.Blocked("unreviewed output schema")
    adapter,version,statuses=ADAPTERS[schema]
    if obj.get("version")!=version:raise n.Blocked("unreviewed output version")
    status=obj.get("status")
    n.need(type(status) is str and status in statuses,"unrecognized source disposition")
    # Reject contradictions in fields used by these known pilot contracts.
    for field,want in {"production_admission":"NOT_GRANTED","execution_permission":"NOT_GRANTED",
      "live_status":"UNKNOWN","physical":"NOT_EXECUTED","execution":"NOT_EXECUTED","fresh_execution":"NOT_EXECUTED",
      "media_processing":"NOT_EXECUTED","cho_registration":"NOT_CHANGED"}.items():
        if field in obj:n.need(obj[field]==want,"source scope contradiction")
    # Do not echo raw fields, input pathname, origin claims, timestamps or payload.
    # This preserves the identity of the source bytes without assigning truth.
    return {"schema":"fm1.nexus.envelope/v1-draft","version":"1.0.0-pre1",
            "status":"METADATA_INSPECTED","adapter_id":adapter,"native_schema":schema,
            "native_version":version,"reported_disposition":status,
            "source_result_sha256":n.digest(raw),"source_result_bytes":len(raw),
            "source_authenticity":"NOT_VERIFIED","evidence_verification":"NOT_EXECUTED",
            "live_status":"UNKNOWN","execution":"NOT_EXECUTED","physical":"NOT_EXECUTED",
            "production_admission":"NOT_GRANTED","consumer_ack":"NOT_RECORDED",
            "independent_review":"PENDING","scope":"LOCAL_METADATA_ONLY"}
def main(argv=None):
    try:
        p=n.Parser(description=__doc__);p.add_argument("--workspace",required=True);p.add_argument("file")
        a=p.parse_args(argv);out=inspect(n.bounded_read(a.workspace,a.file,n.MAX_JSON));code=0
    except n.Blocked as e:out={"status":"BLOCKED","reason":str(e)};code=3
    except (n.Rejected,OSError,ValueError,TypeError,KeyError,RecursionError,OverflowError):
        out={"status":"REJECTED","reason":"invalid or inaccessible local result"};code=2
    out.update(schema="fm1.nexus.envelope/v1-draft",version="1.0.0-pre1",
      source_authenticity="NOT_VERIFIED",execution="NOT_EXECUTED",physical="NOT_EXECUTED",
      production_admission="NOT_GRANTED",consumer_ack="NOT_RECORDED",live_status="UNKNOWN")
    print(json.dumps(out,sort_keys=True,ensure_ascii=True,allow_nan=False));return code
if __name__=="__main__":raise SystemExit(main())

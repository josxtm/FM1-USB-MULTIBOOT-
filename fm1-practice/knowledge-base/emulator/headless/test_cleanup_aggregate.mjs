import { aggregateCleanup } from './cleanup_aggregate.mjs';
function testAggregate(aggregateCleanup){
 const p=x=>x.repeat(64), a={consumer:"screen",request:p("a"),receipt:p("b")},b={consumer:"fwi-001",request:p("c"),receipt:p("d")},sha=p("e");
 const i={schema:"fm1.cleanup.aggregate/v1",run:1,run_attempt:1,artifact_id:2,artifact_sha256:sha,terminal:true,requests:[a,b]};
 const r=[a,b].map(x=>({...x,run:1,run_attempt:1,artifact_id:2,artifact_sha256:sha,capture_verified:true,drive_readback:sha,dropbox_readback:sha,ack_verified:true}));
 const check=(name,i,r,s="KEEP")=>{const out=aggregateCleanup(i,r);if(out.status!==s||out.delete_logs!==false||(s==="KEEP"&&out.delete_artifact_ids.length))throw Error(name);return name};
 return [check("two complete acknowledgments",i,r,"ELIGIBLE_FOR_REVIEW"),check("one absent",i,[r[0]]),check("one ack missing",i,[r[0],{...r[1],ack_verified:false}]),check("one replica bad",i,[r[0],{...r[1],dropbox_readback:p("f")}]),check("wrong artifact",i,[r[0],{...r[1],artifact_id:3}]),check("wrong run",i,[r[0],{...r[1],run:2}]),check("wrong receipt",i,[r[0],{...r[1],receipt:p("a")}]),check("duplicated evidence",i,[r[0],r[0]]),check("live run",{...i,terminal:false},r),check("malformed inventory",{...i,requests:[a,a]},[r[0],r[0]]),check("extra unknown data",i,[r[0],{...r[1],private_path:"test"}])];
}
console.log(JSON.stringify({passed:testAggregate(aggregateCleanup)}));

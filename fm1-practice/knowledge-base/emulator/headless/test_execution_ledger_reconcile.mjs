import {terminalEvent} from './execution_ledger_reconcile.mjs';
function testTerminalEvent(fn){
 const h=x=>x.repeat(64),job={id:h("a"),claim:h("b"),request:h("c"),revision:"1".repeat(40),state:"running",run:123,run_attempt:1,attempt:1,consumer:"screen"};
 const expected={repository:"josxtm/FM1-USB-MULTIBOOT-",branch:"test/fm1-r01-live-ledger",workflow:".github/workflows/fm1-r01-live-ledger.yml",actor:"javiermansoloredo",dispatch_commit:"2".repeat(40),receipt:h("d"),capabilities:{"lcd.ppm":"CAPTURE_VERIFIED"}};
 const p={repository:expected.repository,head_branch:expected.branch,path:expected.workflow,actor:expected.actor,head_sha:expected.dispatch_commit,event:"push",id:123,run_attempt:1,status:"completed",conclusion:"success"};
 const result={status:"CAPTURE_VERIFIED",source_commit:expected.dispatch_commit,run_id:"123",ledger_job:job.id,ledger_claim:job.claim,consumer_label:"screen",request_sha256:job.request,profile:"native-felucca-184",receipt_sha256:expected.receipt,capabilities:expected.capabilities};
 const a={id:1,run:123,head_sha:expected.dispatch_commit,name:"fm1-ledger-public-capture",expired:false,sha256:h("e"),bytes:123};
 const v={outer_sha256:a.sha256,bytes:123,crc:true,manifest:true,receipt:expected.receipt,request:job.request,claim:job.claim,job:job.id,run:123};
 const o={provider:p,result,artifact:a,readback:v};const pass=(name,o,type)=>{if(fn(job,expected,o).type!==type)throw Error(name);return name};const reject=(name,o)=>{try{fn(job,expected,o)}catch{return name}throw Error("accepted "+name)};
 return [pass("verified",o,"verified"),pass("terminal cancelled",{provider:{...p,conclusion:"cancelled"}},"terminal_failure"),reject("running",{...o,provider:{...p,status:"in_progress"}}),reject("wrong run",{...o,provider:{...p,id:124}}),reject("rerun",{...o,provider:{...p,run_attempt:2}}),reject("wrong actor",{...o,provider:{...p,actor:"other"}}),reject("wrong claim",{...o,result:{...result,ledger_claim:h("f")}}),reject("wrong capabilities",{...o,result:{...result,capabilities:{}}}),reject("wrong receipt",{...o,result:{...result,receipt_sha256:h("f")}}),reject("expired artifact",{...o,artifact:{...a,expired:true}}),reject("bad readback",{...o,readback:{...v,outer_sha256:h("f")}}),reject("no readback",{...o,readback:null})];
}
console.log(JSON.stringify({passed:testTerminalEvent(terminalEvent)}));

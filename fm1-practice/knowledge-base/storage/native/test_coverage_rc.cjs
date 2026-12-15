// Regression: actual 17-item queue split into two 12-item cycles. Synthetic only.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {test}=require('node:test');
const src=fs.readFileSync(__dirname+'/FM1-STORAGE-v0.4.1-RC.gs','utf8');
const manifest=JSON.parse(fs.readFileSync(__dirname+'/acquisition-queue.json','utf8'));
const plain=x=>JSON.parse(JSON.stringify(x));
function setup(){
 const ctx=vm.createContext({console:{log(){}},manifest:plain(manifest)});
 new vm.Script(src).runInContext(ctx);const run=s=>vm.runInContext(s,ctx);
 run('var all=[...fm1QueueManifest_(manifest).items,...FM1_BATCH_ITEMS];');
 return {ctx,run};
}
function runner(){
 const t=setup(),props=new Map(),logs=[],state={schema:'fm1.queue.state/v1',revision:0,items:[],rules:[],attempts:{},conflicts:[]};
 Object.assign(t.ctx,{state,logs,props,PropertiesService:{getScriptProperties:()=>({setProperty:(k,v)=>props.set(k,v)})},LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},Utilities:{getUuid:()=> 'id',newBlob:body=>({body,getDataAsString:()=>body})},DriveApp:{getFileById:()=>t.ctx.lastFile},console:{log:s=>logs.push(JSON.parse(s))}});
 t.run("fm1BatchOwner_=()=> 'owner'; fm1BatchRoot_=()=>({}); fm1BatchDir_=(root,name)=>name==='07-HISTORY'?{createFile:blob=>{lastFile={getId:()=> 'r',getBlob:()=>blob};return lastFile;}}:{}; var lastFile; fm1BatchPrivate_=f=>f; fm1HubRun=()=>undefined; fm1QueueLoadState_=()=>state; fm1QueueFetch_=()=>fm1QueueManifest_(manifest); fm1QueueSnapshot_=()=>({rows:[]}); fm1QueueSaveState_=(i,o,p,s)=>{}; fm1QueueVersionGuard_=()=>{}; fm1BatchAcquire_=(r,i)=>state.attempts[fm1QueueKey_(i)]?'VERIFIED_EXISTING':'VERIFIED_NEW';");
 return {...t,props,logs};
}
test('real queue first rotation is healthy but incomplete, next reaches complete despite rotation',()=>{
 const t=runner(),n=t.run('all.length');assert.ok(n>12);
 const first=plain(t.run('fm1BatchRun()'));
 assert.equal(first.cycleOk,true);assert.equal(first.ok,false);assert.equal(first.coverage.verified,12);assert.equal(first.coverage.pending,n-12);assert.equal(first.rotationDeferred,n-12);assert.equal(t.props.get('FM1_BATCH_LAST_OK'),'false');
 for(let i=0;i<Math.ceil(n/12)-1;i++)t.run('fm1BatchRun()');
 const last=plain(t.run('fm1BatchRun()'));
 assert.equal(last.ok,true);assert.equal(last.coverage.verified,n);assert.equal(last.coverage.pending,0);assert.ok(last.deferred>0);assert.equal(t.props.get('FM1_BATCH_LAST_OK'),'true');
 assert.ok(t.logs.some(x=>x.state==='FWI_ITEM_PROGRESS'));
});
test('failed latest verification replaces historical success',()=>{
 const t=setup();t.run("var attempts=Object.fromEntries(all.map(i=>[fm1QueueKey_(i),{utc:1,state:'VERIFIED_EXISTING',sha:i.sha}])); attempts[fm1QueueKey_(all[0])].state='SOURCE_HTTP_404';");
 const c=plain(t.run('fm1QueueCoverage_(all,attempts,new Set())'));assert.equal(c.failed,1);assert.equal(c.pending,1);assert.equal(c.verified,c.total-1);
});
test('blocked conflict and wrong digest cannot inflate coverage; legacy success migrates',()=>{
 const t=setup();t.run("var attempts=Object.fromEntries(all.map(i=>[fm1QueueKey_(i),{utc:1,state:'VERIFIED_EXISTING'}])); attempts[fm1QueueKey_(all[0])].sha='f'.repeat(64);");
 const c=plain(t.run('fm1QueueCoverage_(all,attempts,new Set([fm1QueueKey_(all[1])]))'));assert.equal(c.failed,1);assert.equal(c.blocked,1);assert.equal(c.pending,2);assert.equal(c.verified,c.total-2);
});
test('live cycle with stale manifest cannot report OK even if coverage complete',()=>{
 const t=runner();t.run("state.items=fm1QueueManifest_(manifest).items;state.rules=fm1QueueManifest_(manifest).rules;state.revision=manifest.revision;state.attempts=Object.fromEntries(all.map(i=>[fm1QueueKey_(i),{utc:1,state:'VERIFIED_EXISTING',sha:i.sha}]));fm1QueueFetch_=()=>{throw Error('QUEUE_HTTP_503')};");
 const r=plain(t.run('fm1BatchRun()'));assert.equal(r.coverage.pending,0);assert.equal(r.ok,false);assert.equal(r.cycleOk,false);
});
test('missing Hub snapshot and real download failure cannot pass',()=>{
 const t=runner();t.run("fm1QueueSnapshot_=()=>null;fm1BatchAcquire_=(r,i)=>{throw Error('SOURCE_HTTP_404')};");
 const r=plain(t.run('fm1BatchRun()'));assert.equal(r.cycleOk,false);assert.equal(r.ok,false);assert.equal(r.coverage.failed,12);
});

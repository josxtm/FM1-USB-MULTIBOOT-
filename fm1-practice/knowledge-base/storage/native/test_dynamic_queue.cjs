// Local synthetic tests: no network or private Google credentials.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {test}=require('node:test');
const src=fs.readFileSync(__dirname+'/FM1-STORAGE-v0.4.gs','utf8');
const manifest=JSON.parse(fs.readFileSync(__dirname+'/acquisition-queue-v1.fixture.json','utf8'));
const plain=x=>JSON.parse(JSON.stringify(x));
function setup(){
  const ctx=vm.createContext({console:{log(){}},manifest:plain(manifest)});
  new vm.Script(src).runInContext(ctx);
  return {ctx,run:s=>vm.runInContext(s,ctx)};
}
test('script parses, retains installed handler and all public entry points',()=>{
  const t=setup();
  for(const name of ['fm1DriveProbe','fm1AcquireV15','fm1BatchRun','fm1BatchEnableDaily','fm1BatchDisableDaily','fm1HubRun','fm1StorageCheck'])assert.equal(typeof t.ctx[name],'function');
});
test('real queue normalizes three SLOOP versions and Felucca, no arbitrary input URL',()=>{
  const t=setup(),m=plain(t.run('fm1QueueManifest_(manifest)'));
  assert.equal(m.items.length,4);assert.equal(m.rules.length,2);
  assert.deepEqual(m.items.filter(i=>i.id==='sloop').map(i=>i.version),['2.8.5','2.8.4','2.8.3']);
  assert.equal(m.items[0].url,'https://raw.githubusercontent.com/isod89/sloop-fm1/v2.8.5/docs/firmware/sloop-2.8.5.fwsc');
  assert.equal(m.items[1].url,'https://github.com/hugelton/Felucca/releases/download/v1.8.5/felucca-1.8.5.fwsc');
  t.run("manifest.items[0].url='https://evil.invalid/private'");
  assert.equal(t.run('fm1QueueManifest_(manifest).items[0].url'),m.items[0].url);
});
test('reject invalid path, hash, version, repo, or license before acquisition',()=>{
  const t=setup();for(const [field,value] of [['dir','docs/../firmware'],['repo','evil.invalid/../x'],['sha','0'],['name','a.zip'],['version','../a'],['license','']]){
    t.ctx.item={...manifest.items[0],[field]:value};assert.throws(()=>t.run('fm1QueueItem_(item)'),/QUEUE_ITEM_SCHEMA/);
  }
});
test('approved Hub update only: strict author, chip, license, tag and beta',()=>{
  const t=setup();const row={id:'sloop',repo:'isod89/sloop-fm1',chip:'new',license:'GPL-3.0',state:'CANDIDATE_REVIEW',beta:false,version:'2.8.6',tag:'v2.8.6',release:'https://github.com/isod89/sloop-fm1/releases/tag/v2.8.6',size:610076,sha256:'a'.repeat(64)};
  t.ctx.snapshot={rows:[row]};
  assert.equal(t.run('fm1QueueFromHub_(snapshot,manifest.rules)[0].version'),'2.8.6');
  for(const patch of [{repo:'other/sloop'},{chip:'old'},{license:'unknown'},{tag:'wrong'},{beta:true},{state:'METADATA_ONLY'},{id:'unknown'},{sha256:null}]){
    t.ctx.snapshot={rows:[{...row,...patch}]};assert.equal(t.run('fm1QueueFromHub_(snapshot,manifest.rules).length'),0);
  }
});
test('history retained, same version changed hash blocked, alias not duplicated',()=>{
  const t=setup();t.run('var initial=fm1QueueManifest_(manifest).items;');
  t.run("var change={...initial[0],sha:'f'.repeat(64)}; var alias={...initial[0],id:'alias'};");
  const m=plain(t.run('fm1QueueMerge_(initial,[change,alias],FM1_BATCH_ITEMS,[])'));
  assert.equal(m.items.length,4);assert.equal(m.conflicts.length,1);assert.equal(m.aliases.length,1);
  assert.equal(m.items[0].sha,manifest.items[0].sha);
  t.ctx.merged=m;
  assert.equal(t.run('fm1QueueMerge_(merged.items,[],FM1_BATCH_ITEMS,merged.conflicts).conflicts.length'),1);
  assert.equal(t.run('fm1QueuePlan_(merged.items,{},new Set(merged.conflicts.map(c=>c.key)),12).length'),3);
});
test('never-attempted pins precede retries and verified older entries; bounded fair rotation',()=>{
  const t=setup();t.run('var initial=fm1QueueManifest_(manifest).items;');
  const r=plain(t.run("fm1QueuePlan_(initial,{'sloop@2.8.5':{utc:20,state:'VERIFIED_NEW'},'felucca@1.8.5':{utc:10,state:'SOURCE_HTTP_404'}},new Set(),3)"));
  assert.deepEqual(r.map(i=>i.id+'@'+i.version),['sloop@2.8.4','sloop@2.8.3','felucca@1.8.5']);
});
test('existing different-hash folder blocks before download',()=>{
  const t=setup();t.run("var item=fm1QueueManifest_(manifest).items[0]; var version={getFolders:()=>{let n=0;return{hasNext:()=>n===0,next:()=>{n++;return{getName:()=> 'f'.repeat(64)}}}}}; fm1BatchDir_=(root,name)=>name===item.id?{}:version;");
  assert.throws(()=>t.run('fm1QueueVersionGuard_({},item,"owner")'),/VERSION_HASH_CONFLICT/);
});
test('persistent queue pointer readback and integrity checks',()=>{
  const t=setup();let n=0;const files=new Map(),props=new Map();
  const index={getId:()=> 'idx',createFile(blob){const f={getId:()=> 'f'+n,getBlob:()=>blob,getParents:()=>{let done=false;return{hasNext:()=>!done,next:()=>{done=true;return index;}}}};n++;const id='f'+n;f.getId=()=>id;files.set(id,f);return f;}};
  const blob=(data)=>({getBytes:()=>Array.from(Buffer.from(data)),getDataAsString:()=>Buffer.from(data).toString('utf8')});
  Object.assign(t.ctx,{index,props:{getProperty:k=>props.get(k),setProperty:(k,v)=>props.set(k,v)},DriveApp:{getFileById:id=>files.get(id)},Utilities:{newBlob:blob,getUuid:()=>String(n),DigestAlgorithm:{SHA_256:'sha'},computeDigest:(_,b)=>Array.from(crypto.createHash('sha256').update(Buffer.from(b)).digest())}});
  t.run('fm1BatchPrivate_=f=>f; var state=fm1QueueLoadState_(index,"owner",props); state.items=fm1QueueManifest_(manifest).items; fm1QueueSaveState_(index,"owner",props,state);');
  assert.equal(t.run('fm1QueueLoadState_(index,"owner",props).items.length'),4);
  const p=JSON.parse(props.get('FM1_QUEUE_STATE_PTR'));p.sha='0'.repeat(64);props.set('FM1_QUEUE_STATE_PTR',JSON.stringify(p));
  assert.throws(()=>t.run('fm1QueueLoadState_(index,"owner",props)'),/QUEUE_STATE_INTEGRITY/);
});
test('daily runner uses Hub guard, saved queue and same handler; errors retained',()=>{
  const t=setup(),states=[],logs=[];
  Object.assign(t.ctx,{states,logs,PropertiesService:{getScriptProperties:()=>({setProperty(){}})},
    LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
    Utilities:{getUuid:()=> 'id',newBlob:body=>({body,getDataAsString:()=>body})},
    DriveApp:{getFileById:()=>t.ctx.lastFile},console:{log:s=>logs.push(JSON.parse(s))}});
  t.run("fm1BatchOwner_=()=> 'owner'; fm1BatchRoot_=()=>({}); fm1BatchDir_=(root,name)=>name==='07-HISTORY'?{createFile:blob=>{lastFile={getId:()=> 'r',getBlob:()=>blob};return lastFile;}}:{}; var lastFile; fm1BatchPrivate_=f=>f; fm1HubRun=()=>undefined; fm1QueueLoadState_=()=>({schema:'fm1.queue.state/v1',revision:0,items:[],rules:[],attempts:{},conflicts:[]}); fm1QueueFetch_=()=>fm1QueueManifest_(manifest); fm1QueueSnapshot_=()=>null; fm1QueueSaveState_=(i,o,p,s)=>states.push(JSON.parse(JSON.stringify(s))); fm1QueueVersionGuard_=()=>{}; fm1BatchAcquire_=(r,i)=>i.id==='felucca'&&i.version==='1.8.5'?(()=>{throw Error('SOURCE_HTTP_404')})():'VERIFIED_EXISTING';");
  const r=plain(t.run('fm1BatchRun()'));
  assert.equal(r.hub,'HUB_DAILY_LIMIT');assert.equal(r.items.length,7);assert.equal(r.ok,false);assert.equal(states.length,2);
  assert.equal(states[0].items.length,4);assert.equal(states[1].attempts['felucca@1.8.5'].state,'SOURCE_HTTP_404');
  assert.equal(r.items.filter(i=>i.state==='VERIFIED_EXISTING').length,6);
});

test('current mutable queue parses; distinct versions and SHA-256, fixed identities not repeated',()=>{
  const t=setup();t.ctx.current=JSON.parse(fs.readFileSync(__dirname+'/acquisition-queue.json','utf8'));
  const m=plain(t.run('fm1QueueManifest_(current)'));
  assert.ok(m.items.length>=4);
  assert.equal(new Set(m.items.map(i=>i.id+'@'+i.version)).size,m.items.length);
  assert.equal(new Set(m.items.map(i=>i.sha)).size,m.items.length);
  const merged=plain(t.run('fm1QueueMerge_([],fm1QueueManifest_(current).items,FM1_BATCH_ITEMS,[])'));
  assert.equal(merged.conflicts.length,0);assert.equal(merged.aliases.length,0);
});

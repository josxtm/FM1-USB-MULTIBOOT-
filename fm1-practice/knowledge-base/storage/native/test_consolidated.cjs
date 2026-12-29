const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {test}=require('node:test');
const src=fs.readFileSync(__dirname+'/FM1-STORAGE-v0.3.gs','utf8');
test('consolidated script parses and retains all public entry points',()=>{
  const ctx=vm.createContext({});
  new vm.Script(src).runInContext(ctx);
  for(const name of ['fm1DriveProbe','fm1AcquireV15','fm1BatchRun','fm1BatchEnableDaily','fm1BatchDisableDaily','fm1HubRun','fm1StorageCheck'])assert.equal(typeof ctx[name],'function');
});
test('retains reviewed batch and Hub implementations byte for byte',()=>{
  for(const name of ['AcquireBatch.gs','HubDiscovery.gs'])assert.ok(src.includes(fs.readFileSync(__dirname+'/'+name,'utf8')));
});
test('private owner placeholder present and diagnostic does not write or fetch',()=>{
  let logged;
  const ctx=vm.createContext({console:{log:s=>logged=JSON.parse(s)},ScriptApp:{getProjectTriggers:()=>[{getHandlerFunction:()=> 'fm1BatchRun'}]}});
  new vm.Script(src).runInContext(ctx);
  vm.runInContext("fm1BatchOwner_=()=> 'owner'; fm1BatchRoot_=()=>({}); fm1StorageCheck();",ctx);
  assert.deepEqual(logged,{state:'FM1_STORAGE_CHECK_OK',dailyTriggers:1,hubFunction:true});
  assert.ok(src.includes("const FM1_BATCH_OWNER = 'REPLACE_WITH_OWNER_EMAIL';"));
});

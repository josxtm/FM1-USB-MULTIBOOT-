// Offline test harness: synthetic bytes, no actual Google credentials or network.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const crypto=require('node:crypto');
const {test}=require('node:test');
const src=fs.readFileSync(__dirname+'/AcquireBatch.gs','utf8');
function iterator(xs){let i=0;return{hasNext:()=>i<xs.length,next:()=>xs[i++]};}
function setup(){
  let owner='test@example.invalid', calls=[], files=new Map(), seq=0, triggers=[], props=new Map();
  class File{
    constructor(blob){this.blob=blob;this.id='f'+(++seq);files.set(this.id,this);}
    getOwner(){return {getEmail:()=>owner};}
    getSharingAccess(){return 'PRIVATE';}getEditors(){return [];}getViewers(){return [];}
    getId(){return this.id;}getBlob(){return this.blob;}
  }
  class Folder{
    constructor(){this.dirs=new Map();this.files=[];}
    getOwner(){return {getEmail:()=>owner};}
    getSharingAccess(){return 'PRIVATE';}getEditors(){return [];}getViewers(){return [];}
    getFoldersByName(n){return iterator(this.dirs.has(n)?[this.dirs.get(n)]:[]);}
    createFolder(n){const d=new Folder();this.dirs.set(n,d);return d;}
    getFilesByName(n){return iterator(this.files.filter(f=>f.blob.name===n));}
    createFile(b){const f=new File(b);this.files.push(f);return f;}
  }
  const blob=(data,mime,name)=>({name,getBytes:()=>Array.from(Buffer.from(data)),getDataAsString:()=>Buffer.from(data).toString('utf8')});
  const root=new Folder(), lab=root.createFolder('FM1_FILES').createFolder('FIRMWARE LAB'), originals=lab.createFolder('01-ORIGINALS'),history=lab.createFolder('07-HISTORY');
  const bytes=[70,77,49,0,1,255], sha=crypto.createHash('sha256').update(Buffer.from(bytes)).digest('hex');
  const item={id:'synthetic',version:'1',name:'sample.fwsc',bytes:6,sha,url:'https://github.com/example/example/releases/download/v1/sample.fwsc'};
  let response=()=>({getResponseCode:()=>200,getContent:()=>bytes,getHeaders:()=>({})});
  const ctx=vm.createContext({
    Session:{getEffectiveUser:()=>({getEmail:()=>owner})},
    DriveApp:{Access:{PRIVATE:'PRIVATE'},getRootFolder:()=>root,getFileById:id=>files.get(id)},
    Utilities:{DigestAlgorithm:{SHA_256:'SHA_256'},computeDigest:(_,b)=>Array.from(crypto.createHash('sha256').update(Buffer.from(b)).digest()),newBlob:blob,getUuid:()=>String(++seq)},
    UrlFetchApp:{fetch:u=>{calls.push(u);return response(u);}},
    LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},
    PropertiesService:{getScriptProperties:()=>({setProperty:(k,v)=>props.set(k,v),getProperty:k=>props.get(k)})},
    ScriptApp:{getProjectTriggers:()=>triggers.slice(),deleteTrigger:t=>{triggers=triggers.filter(x=>x!==t);},newTrigger:h=>{let b={timeBased:()=>b,everyDays:()=>b,atHour:()=>b,nearMinute:()=>b,inTimezone:()=>b,create:()=>{triggers.push({getHandlerFunction:()=>h});}};return b;}},
    console:{log(){}}, Date, item, originals, owner
  });
  vm.runInContext(src.replace('REPLACE_WITH_OWNER_EMAIL',owner),ctx);
  return {ctx,run:s=>vm.runInContext(s,ctx),calls,originals,history,bytes,item,setOwner:v=>{owner=v;},setResponse:f=>{response=f;},triggers:()=>triggers,props};
}
test('real batch source declares three unique content pins',()=>{const t=setup();assert.equal(t.run('FM1_BATCH_ITEMS.length'),3);assert.equal(t.run('new Set(FM1_BATCH_ITEMS.map(i=>i.sha)).size'),3);});
test('acquire, readback and repeat without another request',()=>{const t=setup();assert.equal(t.run('fm1BatchAcquire_(originals,item,owner)'),'VERIFIED_NEW');assert.equal(t.run('fm1BatchAcquire_(originals,item,owner)'),'VERIFIED_EXISTING');assert.equal(t.calls.length,1);});
test('hash failure before creation',()=>{const t=setup();t.setResponse(()=>({getResponseCode:()=>200,getContent:()=>[1,2,3],getHeaders:()=>({})}));assert.throws(()=>t.run('fm1BatchAcquire_(originals,item,owner)'),/INTEGRITY_CONFLICT/);assert.equal(t.originals.dirs.size,0);});
test('existing corrupt file never overwritten or fetched',()=>{const t=setup();t.run('fm1BatchAcquire_(originals,item,owner)');const file=t.originals.dirs.get(t.item.id).dirs.get(t.item.version).dirs.get(t.item.sha).files[0];file.blob.getBytes=()=>[0];assert.throws(()=>t.run('fm1BatchAcquire_(originals,item,owner)'),/INTEGRITY_CONFLICT/);assert.equal(t.calls.length,1);});
test('denied redirect never fetched',()=>{const t=setup();t.setResponse(()=>({getResponseCode:()=>302,getHeaders:()=>({Location:'https://evil.invalid/sample'})}));assert.throws(()=>t.run('fm1BatchFetch_(item)'),/REDIRECT_DENIED/);assert.equal(t.calls.length,1);});
test('approved GitHub asset redirect verified',()=>{const t=setup();t.setResponse(u=>u.includes('release-assets.')?{getResponseCode:()=>200,getContent:()=>t.bytes}:{getResponseCode:()=>302,getHeaders:()=>({Location:'https://release-assets.githubusercontent.com/sample'})});assert.equal(t.run('fm1BatchFetch_(item).length'),6);assert.equal(t.calls.length,2);});
test('wrong account rejected before batch',()=>{const t=setup();t.setOwner('other@example.invalid');assert.throws(()=>t.run('fm1BatchRun()'),/OWNER_NOT_VERIFIED/);assert.equal(t.calls.length,0);});
test('trigger requires success; idempotent install and disable',()=>{const t=setup();assert.throws(()=>t.run('fm1BatchEnableDaily()'),/RUN_SUCCESSFUL_BATCH_FIRST/);t.props.set('FM1_BATCH_LAST_OK','true');t.run('fm1BatchEnableDaily()');t.run('fm1BatchEnableDaily()');assert.equal(t.triggers().length,1);t.run('fm1BatchDisableDaily()');assert.equal(t.triggers().length,0);});
test('batch failure persists receipt and blocks trigger',()=>{const t=setup();const r=t.run('fm1BatchRun()');assert.equal(r.ok,false);assert.equal(r.items.length,3);assert.equal(t.history.files.length,1);assert.equal(t.props.get('FM1_BATCH_LAST_OK'),'false');});

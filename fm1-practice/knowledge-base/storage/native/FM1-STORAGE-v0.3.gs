// FM1 STORAGE v0.3 — consolidated replacement; do NOT append.
// Keep existing project and trigger. Owner must be configured privately.
// FM1 native batch v0.2. Set owner in the private copy only.
// Fixed immutable source identities, no remote instructions or arbitrary URLs.
const FM1_BATCH_OWNER = 'REPLACE_WITH_OWNER_EMAIL';
const FM1_BATCH_ITEMS = Object.freeze([
  {id:'m-vave-v15',version:'015',name:'FM-1_015.fwsc',bytes:699956,sha:'db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a',url:'https://raw.githubusercontent.com/m-vave/fm1_open/4c7496daac04a95ff10d1afdcc8f9ead2dbabc41/sdk/firmware/FM-1_015.fwsc',license:'Apache-2.0 recovery image; upstream notices apply'},
  {id:'felucca',version:'1.8.4',name:'felucca-1.8.4.fwsc',bytes:610286,sha:'fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe',url:'https://github.com/hugelton/Felucca/releases/download/v1.8.4/felucca-1.8.4.fwsc',license:'GPL-3.0-only APP; component terms apply'},
  {id:'tether',version:'1.2',name:'tether.fwsc',bytes:612223,sha:'3fbd019be5619e9498a149a38137df98323ea4e66143acdff24cde44e4d274f7',url:'https://raw.githubusercontent.com/utopick/fm1-pocket/70dde7fde2e4567808fb1f4e4a4aecbed6b9f5c4/pocket/vendor/tether.fwsc',license:'Public upstream vendor snapshot; firmware component notices apply; no redistribution authorised by this pilot'}
]);
function fm1BatchOwner_() {
  const owner=FM1_BATCH_OWNER.toLowerCase();
  if (!owner.includes('@') || Session.getEffectiveUser().getEmail().toLowerCase()!==owner) throw Error('OWNER_NOT_VERIFIED');
  return owner;
}
function fm1BatchPrivate_(obj,owner) {
  if (!obj.getOwner() || obj.getOwner().getEmail().toLowerCase()!==owner ||
      obj.getSharingAccess()!==DriveApp.Access.PRIVATE ||
      obj.getEditors().some(u=>u.getEmail().toLowerCase()!==owner) ||
      obj.getViewers().some(u=>u.getEmail().toLowerCase()!==owner)) throw Error('NOT_PRIVATE_OWNER');
  return obj;
}
function fm1BatchDir_(parent,name,owner,create) {
  const matches=parent.getFoldersByName(name);
  if (!matches.hasNext()) return create ? fm1BatchPrivate_(parent.createFolder(name),owner) : null;
  const dir=matches.next();
  if (matches.hasNext()) throw Error('DUPLICATE_FOLDER');
  return fm1BatchPrivate_(dir,owner);
}
function fm1BatchRoot_(owner) {
  let root=DriveApp.getRootFolder();
  for (const name of ['FM1_FILES','FIRMWARE LAB']) {
    root=fm1BatchDir_(root,name,owner,false);
    if (!root) throw Error('ROOT_NOT_FOUND');
  }
  return root;
}
function fm1BatchHash_(bytes) {
  return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,bytes)
      .map(n=>('0'+(n&255).toString(16)).slice(-2)).join('');
}
function fm1BatchCheck_(bytes,item) {
  if (bytes.length!==item.bytes || fm1BatchHash_(bytes)!==item.sha) throw Error('INTEGRITY_CONFLICT');
}
function fm1BatchFetch_(item) {
  // Only release redirects to the explicit GitHub asset hosts; no auth headers.
  let url=item.url;
  for (let hop=0;hop<4;hop++) {
    if (!/^https:\/\/(?:raw\.githubusercontent\.com|github\.com|release-assets\.githubusercontent\.com|objects\.githubusercontent\.com)\//.test(url)) throw Error('REDIRECT_DENIED');
    const r=UrlFetchApp.fetch(url,{method:'get',followRedirects:false,muteHttpExceptions:true});
    const status=r.getResponseCode();
    if (status===200) {const bytes=r.getContent();fm1BatchCheck_(bytes,item);return bytes;}
    if (![301,302,303,307,308].includes(status)) throw Error('SOURCE_HTTP_'+status);
    const h=r.getHeaders();
    const key=Object.keys(h).find(k=>k.toLowerCase()==='location');
    if (!key || typeof h[key]!=='string') throw Error('REDIRECT_MISSING');
    url=h[key];
  }
  throw Error('REDIRECT_LIMIT');
}
function fm1BatchFile_(dir,item,owner) {
  const files=dir.getFilesByName(item.name);
  if (!files.hasNext()) return null;
  const file=files.next();
  if (files.hasNext()) throw Error('DUPLICATE_FILE');
  return fm1BatchPrivate_(file,owner);
}
function fm1BatchRead_(file,item,owner) {
  const reread=fm1BatchPrivate_(DriveApp.getFileById(file.getId()),owner);
  fm1BatchCheck_(reread.getBlob().getBytes(),item);
}
function fm1BatchAcquire_(root,item,owner) {
  const parts=[item.id,item.version,item.sha];
  let dir=root;
  for (const part of parts) {
    dir=fm1BatchDir_(dir,part,owner,false);
    if (!dir) break;
  }
  let file=dir ? fm1BatchFile_(dir,item,owner) : null;
  // Idempotence: validate stored bytes before requesting upstream again.
  if (file) {fm1BatchRead_(file,item,owner);return 'VERIFIED_EXISTING';}
  const bytes=fm1BatchFetch_(item);
  dir=root;
  for (const part of parts) dir=fm1BatchDir_(dir,part,owner,true);
  file=fm1BatchFile_(dir,item,owner);
  if (file) {fm1BatchRead_(file,item,owner);return 'VERIFIED_EXISTING';}
  file=dir.createFile(Utilities.newBlob(bytes,'application/octet-stream',item.name));
  fm1BatchRead_(file,item,owner);
  return 'VERIFIED_NEW';
}
function fm1BatchRun() {
  const owner=fm1BatchOwner_();
  const lock=LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    PropertiesService.getScriptProperties().setProperty('FM1_BATCH_LAST_OK','false');
    const start=Date.now();
    const root=fm1BatchRoot_(owner);
    const originals=fm1BatchDir_(root,'01-ORIGINALS',owner,false);
    const history=fm1BatchDir_(root,'07-HISTORY',owner,false);
    if (!originals || !history) throw Error('DESTINATION_NOT_FOUND');
    const receipt={schema:'fm1.native.batch/v1',utc:new Date().toISOString(),items:[]};
    for (const item of FM1_BATCH_ITEMS) {
      let state;
      if (Date.now()-start>180000) state='DEFERRED_BUDGET';
      else {
        try {state=fm1BatchAcquire_(originals,item,owner);}
        catch(e) {
          // No signed URLs, stack traces or private IDs in persistent receipts.
          const reason=String(e.message||'');
          state=/^(?:SOURCE_HTTP_\d+|INTEGRITY_CONFLICT|REDIRECT_DENIED|REDIRECT_MISSING|REDIRECT_LIMIT|DUPLICATE_FILE|DUPLICATE_FOLDER|NOT_PRIVATE_OWNER)$/.test(reason)?reason:'EXECUTION_ERROR';
        }
      }
      receipt.items.push({id:item.id,version:item.version,sha256:item.sha,bytes_expected:item.bytes,state:state});
    }
    receipt.ok=receipt.items.every(i=>i.state==='VERIFIED_NEW'||i.state==='VERIFIED_EXISTING');
    const name='FWI-BATCH-'+Utilities.getUuid()+'.json';
    const body=JSON.stringify(receipt,null,2);
    const file=history.createFile(Utilities.newBlob(body,'application/json',name));
    if (fm1BatchPrivate_(DriveApp.getFileById(file.getId()),owner).getBlob().getDataAsString('UTF-8')!==body) throw Error('RECEIPT_READBACK_FAILED');
    PropertiesService.getScriptProperties().setProperty('FM1_BATCH_LAST_OK',receipt.ok?'true':'false');
    console.log(JSON.stringify(receipt));
    return receipt;
  } finally {lock.releaseLock();}
}
function fm1BatchEnableDaily() {
  const owner=fm1BatchOwner_();
  const lock=LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    fm1BatchRoot_(owner);
    if (PropertiesService.getScriptProperties().getProperty('FM1_BATCH_LAST_OK')!=='true') throw Error('RUN_SUCCESSFUL_BATCH_FIRST');
    const triggers=ScriptApp.getProjectTriggers().filter(t=>t.getHandlerFunction()==='fm1BatchRun');
    if (triggers.length>1) throw Error('DUPLICATE_TRIGGER');
    if (!triggers.length) ScriptApp.newTrigger('fm1BatchRun').timeBased().everyDays(1).atHour(6).nearMinute(0).inTimezone('Europe/Madrid').create();
    console.log('FM1_BATCH_DAILY_ENABLED');
  } finally {lock.releaseLock();}
}
function fm1BatchDisableDaily() {
  fm1BatchOwner_();
  const lock=LockService.getScriptLock();
  lock.waitLock(5000);
  try {ScriptApp.getProjectTriggers().filter(t=>t.getHandlerFunction()==='fm1BatchRun').forEach(t=>ScriptApp.deleteTrigger(t));}
  finally {lock.releaseLock();}
}

// FM1 Hub discovery v0.1. Requires the reviewed AcquireBatch.gs helpers.
// Discovery only: never download packages, execute remote code, or install triggers here.
const FM1_HUB_URL = 'https://thefirmwarehub.com/catalog.json';
function fm1HubNormalize_(doc) {
  if (!doc || !doc.license || doc.license.license !== 'CC-BY-4.0' ||
      typeof doc.updated !== 'string' || !Array.isArray(doc.firmwares) ||
      !doc.firmwares.length || doc.firmwares.length > 1000) throw Error('HUB_SCHEMA');
  const seen=new Set(), rows=[];
  const bounded=(x,n)=>typeof x==='string' && x.length<=n ? x:null;
  for (const e of doc.firmwares) {
    if (!e || typeof e !== 'object') throw Error('HUB_ENTRY');
    const id=bounded(e.id,128), name=bounded(e.name,256);
    if (!id || !name || seen.has(id)) throw Error('HUB_ID');
    seen.add(id);
    const repo=typeof e.repo==='string' && /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(e.repo)?e.repo:null;
    const sha=typeof e.sha256==='string' && /^[a-fA-F0-9]{64}$/.test(e.sha256)?e.sha256.toLowerCase():null;
    const size=Number.isSafeInteger(e.size)&&e.size>0&&e.size<=16*1024*1024?e.size:null;
    const tag=bounded(e.tag,128), version=bounded(e.version,128);
    const release=repo&&tag&&/^[A-Za-z0-9_.+-]+$/.test(tag)&&e.release==='https://github.com/'+repo+'/releases/tag/'+tag?e.release:null;
    const installs=Number.isSafeInteger(e.installs)&&e.installs>=0?e.installs:null;
    const device=bounded(e.device,64);
    const lic=bounded(e.lic,128);
    rows.push({id,name,author:bounded(e.author,256),repo,version,tag,release,sha256:sha,
      size,device,chip:bounded(e.chip,32),license:lic,installs,beta:e.beta===true,
      state:repo&&release&&sha&&size&&version&&lic&&e.pkg?'CANDIDATE_REVIEW':'METADATA_ONLY'});
  }
  rows.sort((a,b)=>a.id.localeCompare(b.id));
  return rows;
}
function fm1HubDiff_(prior,rows) {
  const old=new Map((prior||[]).map(r=>[r.id,r]));
  const now=new Set(rows.map(r=>r.id));
  const result={baseline:prior===null,added:[],changed:[],removed:[],sameVersionHashChanged:[]};
  for(const row of rows){
    const p=old.get(row.id);
    if(!p){if(prior!==null)result.added.push(row.id);continue;}
    if(p.sha256!==row.sha256 || p.version!==row.version || p.repo!==row.repo || p.release!==row.release ||
      p.size!==row.size || p.chip!==row.chip || p.license!==row.license || p.device!==row.device){
      result.changed.push(row.id);
      if(p.version===row.version&&p.sha256&&row.sha256&&p.sha256!==row.sha256)result.sameVersionHashChanged.push(row.id);
    }
  }
  for(const id of old.keys())if(!now.has(id))result.removed.push(id);
  return result;
}
function fm1HubRank_(rows) {
  // Unknown device labels are not assumed FM-1. Confirm real feed before widening.
  const fm1=rows.filter(r=>typeof r.device==='string'&&/^fm[- ]?1$/i.test(r.device));
  const counted=fm1.filter(r=>r.installs!==null);
  return {fm1Known:fm1.length,unknownDevice:rows.filter(r=>!r.device).length,
    withCounts:counted.length,top20:counted.slice().sort((a,b)=>b.installs-a.installs||a.id.localeCompare(b.id))
      .slice(0,20).map((r,i)=>({rank:i+1,id:r.id,name:r.name,installs:r.installs}))};
}
function fm1HubRun() {
  const owner=fm1BatchOwner_(),lock=LockService.getScriptLock();
  lock.waitLock(5000);
  try{
    const root=fm1BatchRoot_(owner);
    const index=fm1BatchDir_(root,'00-INDEX',owner,false);
    if(!index)throw Error('INDEX_NOT_FOUND');
    const props=PropertiesService.getScriptProperties(), now=Date.now();
    const last=Number(props.getProperty('FM1_HUB_LAST_ATTEMPT')||0);
    if(now-last<86400000){console.log('HUB_DAILY_LIMIT');return;}
    let prior=null;
    const priorId=props.getProperty('FM1_HUB_SNAPSHOT_ID');
    if(priorId){
      const f=fm1BatchPrivate_(DriveApp.getFileById(priorId),owner);
      const parents=f.getParents();let match=false;
      while(parents.hasNext())if(parents.next().getId()===index.getId())match=true;
      const blob=f.getBlob();
      if(!match||fm1BatchHash_(blob.getBytes())!==props.getProperty('FM1_HUB_SNAPSHOT_SHA'))throw Error('HUB_CACHE_INTEGRITY');
      const p=JSON.parse(blob.getDataAsString('UTF-8'));
      if(p.schema!=='fm1.hub.discovery/v1'||!Array.isArray(p.rows))throw Error('HUB_CACHE_SCHEMA');
      prior=p.rows;
    }
    // Count even failed requests; do not retry Hub in the same 24-hour window.
    props.setProperty('FM1_HUB_LAST_ATTEMPT',String(now));
    const r=UrlFetchApp.fetch(FM1_HUB_URL,{method:'get',followRedirects:false,muteHttpExceptions:true,
      headers:{'User-Agent':'MWAVE-FM1-FWI/0.1 (https://github.com/josxtm/FM1-USB-MULTIBOOT-)','Accept':'application/json'}});
    if(r.getResponseCode()!==200)throw Error('HUB_HTTP_'+r.getResponseCode());
    if(r.getContent().length>8*1024*1024)throw Error('HUB_SIZE');
    const doc=JSON.parse(r.getContentText('UTF-8')),rows=fm1HubNormalize_(doc);
    const snap={schema:'fm1.hub.discovery/v1',utc:new Date().toISOString(),source:FM1_HUB_URL,
      attribution:'Firmware list: The Firmware Hub – https://thefirmwarehub.com',
      license:'CC-BY-4.0',changes:'Normalized metadata, rankings and diff; no maker descriptions or artwork copied.',
      sourceUpdated:doc.updated,rows,delta:fm1HubDiff_(prior,rows),ranking:fm1HubRank_(rows)};
    const body=JSON.stringify(snap),blob=Utilities.newBlob(body,'application/json','FWI-HUB-'+Utilities.getUuid()+'.json');
    const sha=fm1BatchHash_(blob.getBytes());
    const f=index.createFile(blob);
    const actual=fm1BatchPrivate_(DriveApp.getFileById(f.getId()),owner).getBlob().getBytes();
    if(fm1BatchHash_(actual)!==sha)throw Error('HUB_READBACK');
    props.setProperties({FM1_HUB_SNAPSHOT_ID:f.getId(),FM1_HUB_SNAPSHOT_SHA:sha});
    console.log(JSON.stringify({state:'HUB_SNAPSHOT_VERIFIED',total:rows.length,delta:snap.delta,ranking:snap.ranking}));
    return snap;
  }finally{lock.releaseLock();}
}


// Compatibility entry points. Reuse shared account checks and transport.
function fm1DriveProbe() {
  const owner=fm1BatchOwner_(),lock=LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    const dir=fm1BatchDir_(fm1BatchRoot_(owner),'02-QUARANTINE',owner,false);
    if(!dir)throw Error('QUARANTINE_NOT_FOUND');
    const item={name:'FM1-NATIVE-F02-PROBE-v1.bin',bytes:6,sha:'36912d1fbc28fac5833812185ec56913e387cfac9944b664136ecd06e15ebef6'};
    const bytes=[70,77,49,0,1,-1];
    fm1BatchCheck_(bytes,item);
    let file=fm1BatchFile_(dir,item,owner);
    const state=file?'VERIFIED_EXISTING':'VERIFIED_NEW';
    if(!file)file=dir.createFile(Utilities.newBlob(bytes,'application/octet-stream',item.name));
    fm1BatchRead_(file,item,owner);
    console.log(JSON.stringify({state,bytes:item.bytes,sha256:item.sha}));
  }finally{lock.releaseLock();}
}
function fm1AcquireV15() {
  const owner=fm1BatchOwner_(),lock=LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    const dir=fm1BatchDir_(fm1BatchRoot_(owner),'01-ORIGINALS',owner,false);
    if(!dir)throw Error('ORIGINALS_NOT_FOUND');
    const item=FM1_BATCH_ITEMS[0];
    const state=fm1BatchAcquire_(dir,item,owner);
    console.log(JSON.stringify({state,filename:item.name,bytes:item.bytes,sha256:item.sha}));
  }finally{lock.releaseLock();}
}
// Read-only diagnostic: no trigger creation, deletion, or network access.
function fm1StorageCheck() {
  const owner=fm1BatchOwner_();
  fm1BatchRoot_(owner);
  const daily=ScriptApp.getProjectTriggers().filter(t=>t.getHandlerFunction()==='fm1BatchRun');
  console.log(JSON.stringify({state:'FM1_STORAGE_CHECK_OK',dailyTriggers:daily.length,hubFunction:typeof fm1HubRun==='function'}));
}

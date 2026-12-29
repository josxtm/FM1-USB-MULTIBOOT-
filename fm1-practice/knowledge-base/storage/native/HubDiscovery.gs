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

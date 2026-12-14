// Public-source transport smoke test. No Drive credentials, uploads or artifacts.
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/FM1-STORAGE-v0.4.gs','utf8');
const ctx=vm.createContext({});new vm.Script(src).runInContext(ctx);
const allowed=new Set(['raw.githubusercontent.com','github.com','release-assets.githubusercontent.com','objects.githubusercontent.com']);
async function get(url,limit){
  for(let n=0;n<4;n++){
    const u=new URL(url);if(u.protocol!=='https:'||!allowed.has(u.hostname)||u.username||u.password||u.port)throw Error('REDIRECT_DENIED');
    const r=await fetch(u,{redirect:'manual',headers:{'Cache-Control':'no-cache'},signal:AbortSignal.timeout(25000)});
    if([301,302,303,307,308].includes(r.status)){url=new URL(r.headers.get('location'),u).href;continue;}
    if(r.status!==200)throw Error('HTTP_'+r.status);
    const bytes=Buffer.from(await r.arrayBuffer());if(bytes.length>limit)throw Error('SIZE');return bytes;
  }throw Error('REDIRECT_LIMIT');
}
(async()=>{
  const runtime=vm.runInContext('FM1_QUEUE_URL',ctx);
  const local=fs.readFileSync(__dirname+'/acquisition-queue.json');
  const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
  let transportOK=true;
  let bytes=await get(runtime,1024*1024);
  console.log('QUEUE_RUNTIME_REVISION '+JSON.parse(bytes.toString('utf8')).revision);
  if(!bytes.equals(local)){
    console.log('QUEUE_RUNTIME_MISMATCH '+digest(bytes)+' expected '+digest(local));
    const fresh=new URL(runtime);fresh.searchParams.set('review',process.env.GITHUB_SHA||digest(local));
    bytes=await get(fresh.href,1024*1024);
    if(bytes.equals(local))console.log('QUEUE_CACHE_BYPASS_MATCH');
    else {
      console.log('QUEUE_CACHE_BYPASS_MISMATCH '+digest(bytes));
      transportOK=false;
      console.log('QUEUE_RUNTIME_NOT_CURRENT; verifying reviewed checkout separately');
      bytes=local;
    }
  }else console.log('QUEUE_RUNTIME_MATCH');
  assert.ok(bytes.equals(local),'queue bytes must match reviewed checkout');
  ctx.doc=JSON.parse(bytes.toString('utf8'));const m=vm.runInContext('fm1QueueManifest_(doc)',ctx);
  let failed=0;
  for(const item of m.items){
    try{
      const data=await get(item.url,16*1024*1024);
      const sha=crypto.createHash('sha256').update(data).digest('hex');
      assert.equal(data.length,item.bytes);assert.equal(sha,item.sha);
      console.log('SOURCE_VERIFIED '+item.id+' '+item.version+' '+data.length+' '+sha);
    }catch(e){failed++;console.log('SOURCE_FAILED '+item.id+' '+item.version+' '+String(e.message).slice(0,120));}
  }
  console.log('SOURCE_TOTAL '+m.items.length+' PASS '+(m.items.length-failed)+' FAIL '+failed);
  console.log('QUEUE_TRANSPORT '+(transportOK?'PASS':'BLOCKED_STALE'));
  if(failed||!transportOK)process.exitCode=1;
})().catch(e=>{console.error(String(e.message));process.exitCode=1;});

// Read-only review of original Hortator release packages. No private inputs.
const crypto=require('node:crypto');
const repo='DeadActive/hortator';
const versions=['1.0.1','1.0.0','0.26.0'];
const hosts=new Set(['github.com','release-assets.githubusercontent.com','objects.githubusercontent.com']);
async function bytes(url){
 for(let n=0;n<4;n++){
  const u=new URL(url);if(u.protocol!=='https:'||!hosts.has(u.hostname)||u.username||u.password||u.port)throw Error('REDIRECT_DENIED');
  const r=await fetch(u,{redirect:'manual',signal:AbortSignal.timeout(25000)});
  if([301,302,303,307,308].includes(r.status)){url=new URL(r.headers.get('location'),u).href;continue;}
  if(!r.ok)throw Error('HTTP_'+r.status);
  const a=Buffer.from(await r.arrayBuffer());if(a.length>16*1024*1024)throw Error('SIZE');return a;
 }throw Error('REDIRECT_LIMIT');
}
(async()=>{
 for(const version of versions){
  const tag='drum-v'+version;
  const r=await fetch('https://api.github.com/repos/'+repo+'/releases/tags/'+tag,{headers:{Accept:'application/vnd.github+json','User-Agent':'MWAVE-FM1-FWI/1.0'},signal:AbortSignal.timeout(25000)});
  if(!r.ok)throw Error(tag+' API_HTTP_'+r.status);
  const rel=await r.json();if(rel.draft||rel.tag_name!==tag)throw Error('RELEASE_ID');
  const names=['hortator-'+version+'.fwsc','hortator-'+version+'-bluetooth.fwsc'];
  for(const name of names){
   const a=rel.assets.find(a=>a.name===name);
   if(!a){console.log('HORTATOR_ABSENT '+JSON.stringify({tag,name}));continue;}
   if(a.browser_download_url!=='https://github.com/'+repo+'/releases/download/'+tag+'/'+name)throw Error('URL_ID');
   const b=await bytes(a.browser_download_url),sha=crypto.createHash('sha256').update(b).digest('hex');
   if(b.length!==a.size||a.digest&&a.digest!=='sha256:'+sha)throw Error('INTEGRITY');
   console.log('HORTATOR_VERIFIED '+JSON.stringify({version,tag,name,bytes:b.length,sha,digest:a.digest??null,prerelease:rel.prerelease,published:rel.published_at}));
  }
 }
})().catch(e=>{console.error(String(e.message));process.exitCode=1;});

// Read-only upstream release inventory. No Drive access, no Hub request.
const crypto=require('node:crypto');
const targets=[
 {id:'coralflower',repo:'FicusFicusov/CoralFlower',tag:'v8.0.2',sha:'73aa165f10e0340b53fe6d8b5b656b6e68ade46610bf0ef86aaabf9e91e594e1',size:610313},
 {id:'clipper',repo:'isod89/clipper-fm1',tag:'v1.3.1',sha:'b29d53498a7bc40eb6d8409270b15b53576a6d116c2839217ac6210bf96e752a',size:610105},
 {id:'frasil',repo:'styvesgoupil/frasil',tag:'v3.5',sha:'957e9ee83e6293a7b2f85809350ab625db9e69e7602c0eb921c5436a18f05703',size:616816}
];
const allowed=new Set(['github.com','release-assets.githubusercontent.com','objects.githubusercontent.com']);
async function get(url,limit){
 for(let n=0;n<4;n++){
  const u=new URL(url);if(u.protocol!=='https:'||!allowed.has(u.hostname)||u.username||u.password||u.port)throw Error('REDIRECT_DENIED');
  const r=await fetch(u,{redirect:'manual',signal:AbortSignal.timeout(25000)});
  if([301,302,303,307,308].includes(r.status)){url=new URL(r.headers.get('location'),u).href;continue;}
  if(r.status!==200)throw Error('HTTP_'+r.status);
  const bytes=Buffer.from(await r.arrayBuffer());if(bytes.length>limit)throw Error('SIZE');return bytes;
 }throw Error('REDIRECT_LIMIT');
}
(async()=>{
 for(const t of targets){
  try{
   const r=await fetch('https://api.github.com/repos/'+t.repo+'/releases?per_page=15',{headers:{Accept:'application/vnd.github+json','User-Agent':'MWAVE-FM1-FWI/1.0'},signal:AbortSignal.timeout(25000)});
   if(!r.ok)throw Error('API_HTTP_'+r.status);
   const rows=(await r.json()).filter(x=>!x.draft&&!x.prerelease).sort((a,b)=>Date.parse(b.published_at)-Date.parse(a.published_at));
   const ix=rows.findIndex(x=>x.tag_name===t.tag);
   if(ix<0)throw Error('TAG_NOT_FOUND');
   console.log('RELEASE_HISTORY '+JSON.stringify({id:t.id,anchor:t.tag,history:rows.slice(ix,ix+3).map(x=>({tag:x.tag_name,published:x.published_at,assets:x.assets.filter(a=>/\.fwsc$/i.test(a.name)).map(a=>({name:a.name,size:a.size,digest:a.digest??null}))}))}));
   const release=rows[ix],assets=release.assets.filter(a=>/\.fwsc$/i.test(a.name)&&(t.name?t.name.test(a.name):a.size===t.size));
   const matches=[];
   for(const a of assets){
    if(!/^[A-Za-z0-9][A-Za-z0-9_.+-]*\.fwsc$/i.test(a.name)||a.browser_download_url!=='https://github.com/'+t.repo+'/releases/download/'+t.tag+'/'+a.name)continue;
    const bytes=await get(a.browser_download_url,16*1024*1024),sha=crypto.createHash('sha256').update(bytes).digest('hex');
    if(bytes.length!==a.size||a.digest&&a.digest!=='sha256:'+sha||t.sha&&t.sha!==sha)continue;
    matches.push({name:a.name,size:bytes.length,sha,releaseDigest:a.digest??null,tag:t.tag,repo:t.repo});
   }
   console.log('RELEASE_MATCH '+JSON.stringify({id:t.id,matches}));
  }catch(e){console.log('RELEASE_BLOCKED '+JSON.stringify({id:t.id,reason:String(e.message).slice(0,100)}));}
 }
})().catch(e=>{console.error(String(e.message));process.exitCode=1;});

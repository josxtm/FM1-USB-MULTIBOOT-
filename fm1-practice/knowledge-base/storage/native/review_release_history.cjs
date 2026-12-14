// Read-only upstream release inventory. No Drive access, no Hub request.
const crypto=require('node:crypto');
const targets=[
 {id:'felucca',repo:'hugelton/Felucca',tag:'v1.8.3',name:/^felucca-1\.8\.3\.fwsc$/i},
 {id:'skiff',repo:'illuminus5/skiff',tag:'v2.8',sha:'a1823a4dc42b130fb7b29272fc093610a21dca7dead790c1bfa387c8852a1d8e',size:610471},
 {id:'amb',repo:'charlesvestal/fm1-amb',tag:'v1.3.3',sha:'e914a867ca9a817830cfb364d375ec5870a0edb68b542570840e8a327fe022c9',size:616816},
 {id:'fmini',repo:'ruppert/fmini-1',tag:'v2.6.0',sha:'625f315af1dcc78ee4251c1626a31b967667c4f396f1bcca454c570930979cf4',size:610220}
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

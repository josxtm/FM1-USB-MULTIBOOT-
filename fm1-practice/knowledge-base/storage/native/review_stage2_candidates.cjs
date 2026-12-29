// Read-only exact release history review, no Hub request or private cloud.
const crypto=require('node:crypto');
const targets=[
 {id:'obervave',repo:'zvenson/obervave',tag:'v4.0',sha:'17724f28fec093f7a21a126a535b46126c6e090ed98a0b8bc83751493201f6a3',size:612280,name:/^obervave-[0-9.]+\.fwsc$/i},
 {id:'mutable',repo:'kidbee85-beep/mutable-dreams',tag:'v2.5',sha:'732081bd3a85aa4b631b1706f66cb60832e943bfd8c305108fc7dee1d077dab2',size:614944,name:null},
 {id:'x0x',repo:'charlesvestal/fm1-x0x',tag:'v1.3.1',sha:'bf42d520804739ce298ebbfdb13176731851b85f95c4c451ce646bc31f91d07b',size:609682,name:/^x0x(?:-[0-9.]+)?\.fwsc$/i}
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
   const r=await fetch('https://api.github.com/repos/'+t.repo+'/releases?per_page=20',{headers:{Accept:'application/vnd.github+json','User-Agent':'MWAVE-FM1-FWI/1.0'},signal:AbortSignal.timeout(25000)});
   if(!r.ok)throw Error('API_HTTP_'+r.status);
   const rows=(await r.json()).filter(x=>!x.draft && (t.id!=='mutable'||!x.prerelease)).sort((a,b)=>Date.parse(b.published_at)-Date.parse(a.published_at));
   const ix=rows.findIndex(x=>x.tag_name===t.tag);
   if(ix<0)throw Error('TAG_NOT_FOUND');
   console.log('REVIEW_HISTORY '+JSON.stringify({id:t.id,newer:rows.slice(0,ix).map(x=>({tag:x.tag_name,pre:x.prerelease})),history:rows.slice(ix,ix+3).map(x=>({tag:x.tag_name,published:x.published_at,pre:x.prerelease,assets:x.assets.filter(a=>/\.fwsc$/i.test(a.name)).map(a=>({name:a.name,size:a.size,digest:a.digest??null}))}))}));
   for(const rel of rows.slice(ix,ix+3)){
    const candidates=rel.assets.filter(a=>/\.fwsc$/i.test(a.name)&&(t.name?t.name.test(a.name):true)&&!/smk37|smk-37|bootloader|debug|test|recovery/i.test(a.name));
    for(const a of candidates){
     if(!/^[A-Za-z0-9][A-Za-z0-9_.+-]*\.fwsc$/i.test(a.name)||a.browser_download_url!=='https://github.com/'+t.repo+'/releases/download/'+rel.tag_name+'/'+a.name)continue;
     try{
      const data=await get(a.browser_download_url,16*1024*1024),sha=crypto.createHash('sha256').update(data).digest('hex');
      if(data.length!==a.size||a.digest&&a.digest!=='sha256:'+sha)throw Error('DIGEST_MISMATCH');
      if(rel.tag_name===t.tag&&(t.sha!==sha||t.size!==data.length))continue;
      console.log('REVIEW_BYTES '+JSON.stringify({id:t.id,tag:rel.tag_name,pre:rel.prerelease,name:a.name,bytes:data.length,sha,publishedDigest:a.digest??null,anchorMatch:rel.tag_name===t.tag}));
     }catch(e){console.log('REVIEW_BLOCKED '+JSON.stringify({id:t.id,tag:rel.tag_name,name:a.name,reason:String(e.message).slice(0,100)}));}
    }
   }
  }catch(e){console.log('REVIEW_BLOCKED '+JSON.stringify({id:t.id,reason:String(e.message).slice(0,100)}));}
 }
})().catch(e=>{console.error(String(e.message));process.exitCode=1;});

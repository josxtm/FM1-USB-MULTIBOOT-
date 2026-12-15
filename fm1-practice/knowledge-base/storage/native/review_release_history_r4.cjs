// Read-only upstream release inventory. No Drive access, no Hub request.
const crypto=require('node:crypto');
const targets=[
 {id:'coralflower',repo:'FicusFicusov/CoralFlower',tag:'v8.0.2',sha:'73aa165f10e0340b53fe6d8b5b656b6e68ade46610bf0ef86aaabf9e91e594e1',size:610313},
 {id:'clipper',repo:'isod89/clipper-fm1',tag:'v1.3.1',sha:'b29d53498a7bc40eb6d8409270b15b53576a6d116c2839217ac6210bf96e752a',size:610105},
 {id:'frasil',repo:'styvesgoupil/frasil',tag:'v3.5',sha:'957e9ee83e6293a7b2f85809350ab625db9e69e7602c0eb921c5436a18f05703',size:616816},
 {"id":"grimm","repo":"GRiMMBIENT/grimm","tag":"v3.0","sha":"0730994764986566214bc2053512f06a88b955c1fc46412d5f4a300a9f9a8112","size":612555},
 {"id":"melodee","repo":"keremimo/melodee","tag":"v1.6.1","sha":"8555dc54670a9e39b352e228cf5fb5ecc877fc2b702f19631f155dd85e58ba66","size":668948},
 {"id":"choralroot","repo":"Quixotic7/ChoralRootFM1","tag":"v0.46","sha":"8f1501b681a26c3985bf9188239023065c80807b731a22c27c22f9549c51f288","size":676628,"labOnly":true},
 {"id":"ghoulbox","repo":"jasonpersinger/ghoulbox-fm1-dungeon-synth","tag":"ghoulbox-v2.4.1","sha":"306b95a341a49f90d17fb4b555d91c10fef8de04ef5d18a4ff8a7ab41c205886","size":610086},
 {"id":"loom","repo":"charlesvestal/fm1-loom","tag":"v0.36","sha":"b47292a885019a7d315c36910675f6cb34a90fb2c42258cd6fc06c7946907f1e","size":723220,"labOnly":true},
 {"id":"h1","repo":"jakehandy/h1","tag":"v0.4.0","sha":"e4c76478e8093d89a108d0f11e8ad3cae299a239ae950eb1cd2a1abafa8045a1","size":616099,"labOnly":true},
 {"id":"niagara","repo":"evanyerburgh/niagara-drift","tag":"v0.5","sha":"45810215988134220278a0dcd8ef397ad580c28d1a84e925cd5d391f1b421f59","size":611729,"labOnly":true},
 {"id":"dub","repo":"sbegueria/fm1-dub","tag":"v1.6.2","sha":"1745bbdb604654cf201bb772d71bf0903902e1c1491a442f9ea6d1849d70623f","size":609975},
 {"id":"karma","repo":"eatyourgreensstudio-dotcom/karma-fm1","tag":"v3.1.6","sha":"e9620b28b2d29f816036dbf40f824b9339da6b68ab0a0cead8c65135152c41e1","size":610092},
 {"id":"tether","repo":"utopick/fm1-pocket","tag":"tether-v1.0","sha":"98e6deff2277889d4880cf655c407d72addcd589b4164bf59fef3dbbdd1a6d35","size":612223}
];
// TOP20 historical variants: only exact primary FM-1 asset names, no SMK/card/1core substitutions.
const prefixes={grimm:'grimm',melodee:'melodee',choralroot:'choralroot',ghoulbox:'ghoulbox',loom:'loom',h1:'h1',niagara:'niagara-drift',dub:'dub',karma:'karma'};
function primaryAssetName(t,tag){
 const p=prefixes[t.id];if(!p)return null;
 const v=tag.match(t.id==='ghoulbox'?/^ghoulbox-v([0-9]+\.[0-9]+(?:\.[0-9]+)?)$/:/^v([0-9]+\.[0-9]+(?:\.[0-9]+)?)$/)?.[1];
 return v?(t.id==='grimm'?'grimm.fwsc':p+'-'+v+'.fwsc'):null;
}
async function verifyHistory(t,rows,ix){
 if(!prefixes[t.id])return;
 const eligible=rows.slice(ix).filter(r=>!r.prerelease&&primaryAssetName(t,r.tag_name));
 if(eligible.length<3){console.log('TOP20_HISTORY_BLOCKED '+JSON.stringify({id:t.id,reason:'INSUFFICIENT_HISTORY',eligible:eligible.length}));return;}
 for(const r of eligible.slice(1,3)){
  const name=primaryAssetName(t,r.tag_name),assets=r.assets.filter(a=>a.name===name);
  if(assets.length!==1){console.log('TOP20_HISTORY_BLOCKED '+JSON.stringify({id:t.id,tag:r.tag_name,reason:'ASSET_NOT_UNIQUE'}));continue;}
  const a=assets[0],expected='https://github.com/'+t.repo+'/releases/download/'+r.tag_name+'/'+name;
  if(a.browser_download_url!==expected||!/^sha256:[0-9a-f]{64}$/.test(a.digest||'')||!Number.isSafeInteger(a.size)||a.size<1||a.size>16*1024*1024){
   console.log('TOP20_HISTORY_BLOCKED '+JSON.stringify({id:t.id,tag:r.tag_name,reason:'INVALID_PIN'}));continue;
  }
  try{
   const bytes=await get(expected,16*1024*1024),sha=crypto.createHash('sha256').update(bytes).digest('hex');
   if(bytes.length!==a.size||a.digest!=='sha256:'+sha)throw Error('DIGEST_MISMATCH');
   console.log('TOP20_HISTORY_MATCH '+JSON.stringify({id:t.id,tag:r.tag_name,name,size:bytes.length,sha,labOnly:t.labOnly===true,repo:t.repo,published:r.published_at}));
  }catch(e){console.log('TOP20_HISTORY_BLOCKED '+JSON.stringify({id:t.id,tag:r.tag_name,reason:String(e.message).slice(0,100)}));}
 }
}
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
   const rows=(await r.json()).filter(x=>!x.draft&&(!x.prerelease||t.labOnly===true)).sort((a,b)=>Date.parse(b.published_at)-Date.parse(a.published_at));
   const ix=rows.findIndex(x=>x.tag_name===t.tag);
   if(ix<0)throw Error('TAG_NOT_FOUND');
   console.log('RELEASE_HISTORY '+JSON.stringify({id:t.id,anchor:t.tag,labOnly:t.labOnly===true,newer:rows.slice(0,ix).map(x=>({tag:x.tag_name,pre:x.prerelease})),history:rows.slice(ix,ix+3).map(x=>({tag:x.tag_name,published:x.published_at,pre:x.prerelease,assets:x.assets.filter(a=>/\.fwsc$/i.test(a.name)).map(a=>({name:a.name,size:a.size,digest:a.digest??null}))}))}));
   const release=rows[ix],assets=release.assets.filter(a=>/\.fwsc$/i.test(a.name)&&(t.name?t.name.test(a.name):a.size===t.size));
   const matches=[];
   for(const a of assets){
    if(!/^[A-Za-z0-9][A-Za-z0-9_.+-]*\.fwsc$/i.test(a.name)||a.browser_download_url!=='https://github.com/'+t.repo+'/releases/download/'+t.tag+'/'+a.name)continue;
    const bytes=await get(a.browser_download_url,16*1024*1024),sha=crypto.createHash('sha256').update(bytes).digest('hex');
    if(bytes.length!==a.size||a.digest&&a.digest!=='sha256:'+sha||t.sha&&t.sha!==sha)continue;
    matches.push({name:a.name,size:bytes.length,sha,releaseDigest:a.digest??null,tag:t.tag,repo:t.repo});
   }
   console.log('RELEASE_MATCH '+JSON.stringify({id:t.id,labOnly:t.labOnly===true,matches}));
   if(matches.length===1)await verifyHistory(t,rows,ix);
  }catch(e){console.log('RELEASE_BLOCKED '+JSON.stringify({id:t.id,reason:String(e.message).slice(0,100)}));}
 }
})().catch(e=>{console.error(String(e.message));process.exitCode=1;});

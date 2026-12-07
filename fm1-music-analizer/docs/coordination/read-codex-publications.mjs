// FM1-PUBLICATION-NOTICE/1. Sin red, sin credenciales y sin despacho.
import { readFileSync } from 'node:fs';
function readInbox(inbox, role, seen=[]){
  const roles=["CodexJav","CodexJos"], sha=/^[a-f0-9]{40}$/, linkPath=/^fm1-music-analizer\/docs\/[A-Za-z0-9._/-]+\.(md|json|zip)$/;
  const keys=(o,k)=>o&&typeof o==="object"&&!Array.isArray(o)&&Object.keys(o).sort().join(",")===[...k].sort().join(",");
  const fail=(m)=>{throw Error(m)};
  const safePath=p=>typeof p==="string"&&linkPath.test(p)&&p.split("/").every(x=>x!==""&&x!=="."&&x!=="..");
  if(!roles.includes(role)||!Array.isArray(seen)||seen.some(x=>typeof x!=="string"||!sha.test(x))) fail("destino/acuse inválido");
  if(!keys(inbox,["schema","notices"])||inbox.schema!=="FM1-PUBLICATION-NOTICE/1"||!Array.isArray(inbox.notices)||inbox.notices.length>500) fail("buzón inválido");
  const notices=[],ids=new Set(),done=new Set(seen);
  for(const n of inbox.notices){
    if(!keys(n,["kind","scope","status","commit","report","bundle","to"])||n.kind!=="PUBLICATION_NOTICE"||n.scope!=="READ_ONLY"||!["READY","FIXTURE","CANCELLED"].includes(n.status)||typeof n.commit!=="string"||!sha.test(n.commit)||!safePath(n.report)||!n.report.endsWith(".md")||(n.bundle!==null&&(!safePath(n.bundle)||!n.bundle.endsWith(".zip")))||!Array.isArray(n.to)||!n.to.length||n.to.some(x=>!roles.includes(x))||new Set(n.to).size!==n.to.length||ids.has(n.commit)) fail("aviso inválido o duplicado");
    ids.add(n.commit);
    if(n.status!=="READY"||!n.to.includes(role)||done.has(n.commit))continue;
    const base="https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/"+n.commit+"/";
    notices.push({id:n.commit,to:role,kind:n.kind,scope:n.scope,report:base+n.report,bundle:n.bundle===null?null:base+n.bundle+"?raw=true",message:"Nuevo informe disponible para consulta. No es una orden de trabajo."});
  }
  return notices;
}
function testInbox(readInbox,fixture){
  const copy=()=>JSON.parse(JSON.stringify(fixture));const live=()=>{const x=copy();x.notices[0].status="READY";return x;};
  const id=fixture.notices[0].commit,cases=[
    ["histórico no envía",()=>readInbox(fixture,"CodexJos").length===0],
    ["dos destinatarios aislados",()=>["CodexJav","CodexJos"].every(r=>readInbox(live(),r)[0].to===r)],
    ["no envía al no destinatario",()=>{const x=live();x.notices[0].to=["CodexJos"];return readInbox(x,"CodexJav").length===0;}],
    ["ACK impide duplicado",()=>readInbox(live(),"CodexJos",[id]).length===0],
    ["cancelado se omite",()=>{const x=live();x.notices[0].status="CANCELLED";return readInbox(x,"CodexJav").length===0;}],
    ["bloquea instrucciones adjuntas",()=>{const x=live();x.notices[0].command="ejecutar";try{readInbox(x,"CodexJos");return false;}catch{return true;}}],
    ["bloquea enlace ajeno",()=>{const x=live();x.notices[0].report="https://example.org/a.md";try{readInbox(x,"CodexJav");return false;}catch{return true;}}],
    ["bloquea traversal",()=>{const x=live();x.notices[0].report="fm1-music-analizer/docs/../a.md";try{readInbox(x,"CodexJav");return false;}catch{return true;}}],
    ["bloquea commit repetido en buzón",()=>{const x=live();x.notices.push({...x.notices[0]});try{readInbox(x,"CodexJav");return false;}catch{return true;}}]
  ];
  return cases.map(([name,fn])=>({name,pass:fn()}));
}
const fixture=()=>JSON.parse(readFileSync(new URL('./CODEX-PUBLICATION-INBOX.json',import.meta.url),'utf8'));
if(process.argv[2]==='--test'){
 const results=testInbox(readInbox,{"schema":"FM1-PUBLICATION-NOTICE/1","notices":[{"kind":"PUBLICATION_NOTICE","scope":"READ_ONLY","status":"FIXTURE","commit":"83ff785e0887549a97b54d63a6c370894aa198ab","report":"fm1-music-analizer/docs/timbre/FM1-SLOPPYLOOPS-INFORME-P0.md","bundle":"fm1-music-analizer/docs/timbre/FM1-SLOPPYLOOPS-POC-EVIDENCIAS.zip","to":["CodexJav","CodexJos"]}]}); console.log(JSON.stringify(results,null,2));
 process.exitCode=Number(results.some(r=>!r.pass));
}else{
 const role=process.argv[2],seenFile=process.argv[3];
 const seen=seenFile?JSON.parse(readFileSync(seenFile,'utf8')):[];
 console.log(JSON.stringify(readInbox(fixture(),role,seen),null,2));
}

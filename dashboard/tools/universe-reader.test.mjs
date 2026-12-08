import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash,webcrypto} from 'node:crypto';
import {createReader,validateGraph} from './universe-reader.mjs';
const REPO='josxtm/FM1-USB-MULTIBOOT-';
const API=`https://api.github.com/repos/${REPO}`;
const HEAD='a'.repeat(40), HEAD2='b'.repeat(40);
const orderTargets=['knowledge-radar','wifi','analyzer','practice'];
const orderIds=orderTargets.map(t=>`orders:${t}:order`);
const edge=(source,target,kind,scope='legacy_protocol')=>({id:`${source}:${target}:${kind}`,source,target,kind,scope,status:'declared',transport_verified:false});
function fixture(){
  const ids=['orders',...orderTargets,...Array.from({length:11},(_,i)=>`fixture-${i}`)];
  return {schema:1,repository:REPO,authority:'descriptive_only',canonical_path:'FM1-UNIVERSE.json',revision:'1.1.0',review_date:'2026-12-08',nodes:ids.map(id=>({id,parent:null,name:id,kind:'fixture'})),edges:[...orderTargets.map(t=>edge('orders',t,'order')),...Array.from({length:19},(_,i)=>edge(ids[i%ids.length],ids[(i+1)%ids.length],`fixture-${i}`))],legacy_protocol_topology:{blob_sha:'6db7a7ba56d05515296082aa6ed5d05afc328c5c',node_count:16,edge_count:23,order_edges:orderIds},protocols:[{id:'auto-resolved'}]};
}
function file(graph=fixture()){
  const raw=Buffer.from(JSON.stringify(graph));
  const sha=createHash('sha1').update(`blob ${raw.length}\0`).update(raw).digest('hex');
  return {type:'file',path:'FM1-UNIVERSE.json',encoding:'base64',size:raw.length,sha,content:raw.toString('base64')};
}
function harness(){
  let time=1000000,head=HEAD,currentFile=file(),error=null;
  const calls=[],cache=new Map();
  const storage={getItem:k=>cache.get(k),setItem:(k,v)=>cache.set(k,v)};
  const opts={crypto:webcrypto,now:()=>time,storage,fetch:async(url,options)=>{
    calls.push(url);
    assert.equal(options.method,'GET');assert.equal(options.credentials,'omit');assert.equal(options.redirect,'error');assert.equal(options.cache,'no-store');
    if(error instanceof Error)throw error;
    if(error)return new Response('',{status:error.status,headers:error.headers});
    if(url===`${API}/commits/main`)return Response.json({sha:head});
    assert.equal(url,`${API}/contents/FM1-UNIVERSE.json?ref=${head}`);
    return Response.json(currentFile);
  }};
  return {opts,calls,cache,advance:ms=>time+=ms,change:(h,f)=>{head=h;currentFile=f;},fail:e=>error=e,reader:()=>createReader(opts)};
}
test('valid graph and exact commit+blob verified; frozen; no events',async()=>{
  const h=harness(),r=h.reader(),s=await r.refresh();
  assert.equal(s.status,'current');assert.equal(s.commit,HEAD);assert.equal(s.blob,file().sha);assert.equal(s.revision,'1.1.0');assert.ok(Object.isFrozen(s.graph.edges[0]));assert.equal(s.events,undefined);assert.equal(h.calls.length,2);
});
test('single flight, min interval, same head avoids duplicate blob fetch',async()=>{
  const h=harness(),r=h.reader(),a=r.refresh(),b=r.refresh();assert.equal(a,b);await a;await r.refresh();assert.equal(h.calls.length,2);h.advance(300000);const s=await r.refresh();assert.equal(s.status,'current');assert.equal(h.calls.length,3);
});
test('new head atomically replaces snapshot',async()=>{
  const h=harness(),r=h.reader();await r.refresh();h.advance(300000);const g=fixture();g.revision='1.2.0';h.change(HEAD2,file(g));const s=await r.refresh();assert.equal(s.revision,'1.2.0');assert.equal(s.commit,HEAD2);assert.equal(h.calls.length,4);
});
test('offline without cache has no graph',async()=>{const h=harness();h.fail(new Error('offline'));const s=await h.reader().refresh();assert.equal(s.status,'unavailable');assert.equal(s.graph,null);});
test('offline cache is stale with original metadata, never fresh',async()=>{
  const h=harness(),r=h.reader(),a=await r.refresh();h.advance(300000);h.fail(new Error('offline'));const b=await h.reader().refresh();assert.equal(b.status,'stale');assert.equal(b.blob,a.blob);assert.equal(b.checkedAt,a.checkedAt);assert.equal(b.reason,'offline');
});
test('cache hash corruption rejected',async()=>{
  const h=harness();await h.reader().refresh();for(const [k,v] of h.cache){const e=JSON.parse(v);e.blob='0'.repeat(40);h.cache.set(k,JSON.stringify(e));}h.fail(new Error('offline'));const s=await h.reader().refresh();assert.equal(s.status,'unavailable');assert.equal(s.graph,null);
});
test('restart validates live file even when head unchanged',async()=>{const h=harness();await h.reader().refresh();await h.reader().refresh();assert.equal(h.calls.length,4);});
test('hash mismatch keeps last verified graph stale',async()=>{
  const h=harness(),r=h.reader(),a=await r.refresh();h.advance(300000);h.change(HEAD2,{...file(),sha:'0'.repeat(40)});const s=await r.refresh();assert.equal(s.status,'stale');assert.equal(s.blob,a.blob);assert.match(s.reason,/SHA mismatch/);
});
test('rate limit honors Retry-After and suppresses retries',async()=>{
  const h=harness(),r=h.reader();await r.refresh();h.advance(300000);h.fail({status:429,headers:{'Retry-After':'600'}});const s=await r.refresh();assert.equal(s.status,'stale');const count=h.calls.length;h.advance(300000);await r.refresh();assert.equal(h.calls.length,count);h.advance(300000);h.fail(null);assert.equal((await r.refresh()).status,'current');
});
for(const [name,mutate] of [
 ['duplicate node',g=>g.nodes.push(g.nodes[0])],['missing endpoint',g=>g.edges[0].target='absent'],['parent cycle',g=>{g.nodes[0].parent=g.nodes[1].id;g.nodes[1].parent=g.nodes[0].id;}],['duplicate edge',g=>g.edges.push(g.edges[0])],['fabricated transport',g=>g.edges[0].transport_verified=true],['extra order',g=>g.edges.push(edge('orders','fixture-0','order','descriptive_only'))],['legacy change',g=>g.legacy_protocol_topology.blob_sha='0'.repeat(40)],['authority change',g=>g.authority='operational'],['duplicate protocol',g=>g.protocols.push(g.protocols[0])]
])test(`reject ${name}`,()=>{const g=fixture();mutate(g);assert.throws(()=>validateGraph(g));});
test('timeout leaves no invented data',async()=>{
  const r=createReader({crypto:webcrypto,timeoutMs:10,fetch:(_url,{signal})=>new Promise((resolve,reject)=>signal.addEventListener('abort',()=>reject(new DOMException('aborted','AbortError')),{once:true}))});const s=await r.refresh();assert.equal(s.status,'unavailable');assert.equal(s.reason,'timeout');
});

// Read-only FM1 Universe consumer. No renderer, scheduler, telemetry or commands.
const REPO = 'josxtm/FM1-USB-MULTIBOOT-';
const API = `https://api.github.com/repos/${REPO}`;
const FILE = 'FM1-UNIVERSE.json';
const LEGACY = '6db7a7ba56d05515296082aa6ed5d05afc328c5c';
const ORDERS = ['orders:knowledge-radar:order','orders:wifi:order','orders:analyzer:order','orders:practice:order'].sort();
const SHA = /^[a-f0-9]{40}$/;
const ID = /^[a-z0-9][a-z0-9_-]{0,79}$/;
const LIMIT = 1024 * 1024;
const KEY = 'fm1.universe.reader.v1';
const MIN = 300000;
const assert = (ok, message) => { if (!ok) throw new Error(message); };
const equal = (a,b) => JSON.stringify(a) === JSON.stringify(b);
const freeze = x => { if (x && typeof x === 'object' && !Object.isFrozen(x)) { Object.freeze(x); Object.values(x).forEach(freeze); } return x; };

export function validateGraph(g) {
  assert(g && g.schema === 1 && g.repository === REPO && g.authority === 'descriptive_only' && g.canonical_path === FILE, 'graph identity/schema');
  assert(/^\d+\.\d+\.\d+$/.test(g.revision) && /^\d{4}-\d{2}-\d{2}$/.test(g.review_date), 'revision/date');
  assert(Array.isArray(g.nodes) && g.nodes.length > 0 && g.nodes.length <= 1000 && Array.isArray(g.edges) && g.edges.length <= 10000, 'graph bounds');
  const nodes = new Map();
  for (const n of g.nodes) {
    assert(n && ID.test(n.id) && !nodes.has(n.id) && typeof n.name === 'string' && n.name.trim() && typeof n.kind === 'string', 'node identity');
    nodes.set(n.id,n);
  }
  for (const n of nodes.values()) {
    const seen = new Set([n.id]);
    let p = n.parent;
    while (p !== null) {
      assert(nodes.has(p) && !seen.has(p), 'parent reference/cycle');
      seen.add(p); p = nodes.get(p).parent;
    }
  }
  const edges = new Set();
  for (const e of g.edges) {
    assert(e && nodes.has(e.source) && nodes.has(e.target) && ID.test(e.kind) && e.id === `${e.source}:${e.target}:${e.kind}` && !edges.has(e.id), 'edge identity/endpoints');
    assert(e.transport_verified === false && ['legacy_protocol','descriptive_only'].includes(e.scope), 'edge authority');
    edges.add(e.id);
  }
  const legacy = g.legacy_protocol_topology;
  assert(legacy && legacy.blob_sha === LEGACY && legacy.node_count === 16 && legacy.edge_count === 23 && Array.isArray(legacy.order_edges) && equal([...legacy.order_edges].sort(),ORDERS), 'legacy reference');
  assert(equal(g.edges.filter(e=>e.kind === 'order').map(e=>e.id).sort(),ORDERS) && g.edges.filter(e=>e.kind === 'order').every(e=>e.scope === 'legacy_protocol'), 'order routes');
  assert(g.edges.filter(e=>e.scope === 'legacy_protocol').length === 23, 'legacy edge count');
  assert(Array.isArray(g.protocols) && g.protocols.every(p=>p && ID.test(p.id)) && new Set(g.protocols.map(p=>p.id)).size === g.protocols.length, 'protocol identities');
  return freeze(g);
}
function decode(content) {
  assert(typeof content === 'string' && content.length <= LIMIT * 2, 'base64 bounds');
  const clean = content.replace(/\s/g,'');
  assert(/^[A-Za-z0-9+/]*={0,2}$/.test(clean) && clean.length % 4 === 0, 'base64 format');
  const raw = Uint8Array.from(atob(clean), c=>c.charCodeAt(0));
  assert(raw.length > 0 && raw.length <= LIMIT, 'blob bounds');
  return raw;
}
async function verify(entry, crypto) {
  assert(entry && SHA.test(entry.commit) && SHA.test(entry.blob) && Number.isFinite(entry.checkedAt) && entry.checkedAt >= 0, 'cache metadata');
  const bytes = decode(entry.content);
  const header = new TextEncoder().encode(`blob ${bytes.length}\0`);
  const joined = new Uint8Array(header.length + bytes.length);
  joined.set(header); joined.set(bytes,header.length);
  const hash = [...new Uint8Array(await crypto.subtle.digest('SHA-1',joined))].map(x=>x.toString(16).padStart(2,'0')).join('');
  assert(hash === entry.blob,'Git blob SHA mismatch');
  const graph = validateGraph(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)));
  return {entry:Object.freeze({...entry}),graph};
}
export function createReader({fetch:fetcher=globalThis.fetch,crypto=globalThis.crypto,storage=null,now=Date.now,intervalMs=MIN,timeoutMs=15000}={}) {
  assert(typeof fetcher === 'function' && crypto?.subtle && typeof now === 'function','missing reader capability');
  assert(Number.isFinite(intervalMs) && intervalMs >= MIN && Number.isFinite(timeoutMs) && timeoutMs > 0,'reader interval/timeout');
  let last=null, loaded=false, verifiedOnline=false, flight=null, next=0, failed=null;
  const snapshot = (status,reason=null) => freeze({status,reason,revision:last?.graph.revision??null,commit:last?.entry.commit??null,blob:last?.entry.blob??null,checkedAt:last?.entry.checkedAt??null,graph:last?.graph??null,nextAttemptAt:next});
  async function restore() {
    if (loaded) return;
    loaded=true;
    try { const raw=storage?.getItem(KEY); if(raw && raw.length<=LIMIT*2+4096) { const v=await verify(JSON.parse(raw),crypto); assert(v.entry.checkedAt<=now(),'future cache'); last=v; } } catch { last=null; }
  }
  async function request(url,signal) {
    const response=await fetcher(url,{method:'GET',credentials:'omit',redirect:'error',cache:'no-store',signal,headers:{Accept:'application/vnd.github+json'}});
    if (!response.ok) {
      if (response.status===403 || response.status===429) {
        const retry=response.headers?.get('Retry-After');
        const reset=response.headers?.get('X-RateLimit-Reset');
        const delay=retry===null || retry===undefined ? 0 : /^\d+$/.test(retry) ? Number(retry)*1000 : Date.parse(retry)-now();
        const until=reset===null || reset===undefined ? 0 : Number(reset)*1000;
        next=Math.max(next,now()+MIN,Number.isFinite(delay)?now()+delay:0,Number.isFinite(until)?until:0);
      }
      throw new Error(`HTTP ${response.status}`);
    }
    const raw=await response.text();
    assert(raw.length<=LIMIT*2+4096,'response bounds');
    return JSON.parse(raw);
  }
  async function run() {
    await restore();
    if (now()<next) return snapshot(failed?(last?'stale':'unavailable'):(last?'current':'unavailable'),failed);
    next=now()+intervalMs;
    const ctrl=new AbortController();
    const timer=setTimeout(()=>ctrl.abort(),timeoutMs);
    try {
      const head=await request(`${API}/commits/main`,ctrl.signal);
      assert(SHA.test(head.sha),'invalid main commit');
      let verified;
      if(verifiedOnline && last && last.entry.commit===head.sha) verified={entry:Object.freeze({...last.entry,checkedAt:now()}),graph:last.graph};
      else {
        const file=await request(`${API}/contents/${FILE}?ref=${head.sha}`,ctrl.signal);
        assert(file.type==='file' && file.path===FILE && file.encoding==='base64' && Number.isInteger(file.size) && file.size>0 && file.size<=LIMIT && SHA.test(file.sha),'unexpected file response');
        assert(decode(file.content).length===file.size,'size mismatch');
        verified=await verify({commit:head.sha,blob:file.sha,content:file.content,checkedAt:now()},crypto);
      }
      last=verified; verifiedOnline=true; failed=null;
      try { storage?.setItem(KEY,JSON.stringify(last.entry)); } catch { /* memory cache remains valid */ }
      return snapshot('current');
    } catch (e) {
      failed=e?.name==='AbortError'?'timeout':String(e?.message??e);
      return snapshot(last?'stale':'unavailable',failed);
    } finally { clearTimeout(timer); }
  }
  return Object.freeze({refresh(){ if(!flight) flight=run().finally(()=>{flight=null;}); return flight; }});
}

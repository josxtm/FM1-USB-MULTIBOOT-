// Real Git processes on disposable local objects. No remotes, hooks or provider actions.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFile, execFileSync } from 'node:child_process';
import { promisify } from 'node:util';
import { createHash } from 'node:crypto';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { appendCAS, decodeLedger } from './execution_ledger_cas.mjs';
import { replay } from './execution_ledger.mjs';
import { terminalEvent } from './execution_ledger_reconcile.mjs';
import { audit } from './audit_execution_ledger.mjs';

const hash = data => createHash('sha256').update(data).digest('hex');
const revision = '1'.repeat(40), id = hash('job'), ref = 'refs/heads/lab';
const s = {type:'submit',id,consumer:'screen',request:hash('q'),revision,classification:'PUBLIC_SYNTHETIC_TEST'};
const claim = {type:'claim',id,attempt:1,claim:hash('first')};
const bind = {...claim,type:'bind',run:111,run_attempt:1,revision};
const retry = {type:'retry',id,attempt:1,approval:hash('review')};
const line = obj => JSON.stringify(obj)+'\n';
const env = {PATH:process.env.PATH,GIT_CONFIG_GLOBAL:'/dev/null',GIT_CONFIG_NOSYSTEM:'1',
  GIT_AUTHOR_NAME:'lab',GIT_COMMITTER_NAME:'lab',GIT_AUTHOR_EMAIL:'lab@example.invalid',
  GIT_COMMITTER_EMAIL:'lab@example.invalid',LC_ALL:'C'};

function repo(t) {
  const cwd = mkdtempSync(join(tmpdir(),'r01-'));
  t.after(() => rmSync(cwd,{recursive:true,force:true}));
  const git = (args,input) => execFileSync('git',args,{cwd,env,input,encoding:'utf8'}).trimEnd();
  git(['init','--bare','--object-format=sha1','-q']);
  const file = 'ledger.jsonl';
  const commit = (parent, content, policy='pinned') => {
    const blob = text => git(['hash-object','-w','--stdin'],text);
    const tree = git(['mktree'], '100644 blob '+blob(content)+'\t'+file+'\n100644 blob '+blob(policy)+'\tpolicy\n');
    return git(['commit-tree',tree,...(parent?['-p',parent]:[]),'-m','fixture']);
  };
  const initial = commit(null,line(s));
  git(['update-ref',ref,initial]);
  const pin = {commit:initial,file,sha256:hash(line(s))};
  const head = () => git(['rev-parse',ref]);
  const check = (tip=head()) => audit(cwd,pin,tip);
  const stats = {writes:0,conflicts:0};
  function adapter({barrier,loseReply=false}={}) {
    let base;
    return {
      async read() {
        base = head();
        check(base);
        const blob = git(['rev-parse',base+':'+file]);
        const content = git(['cat-file','blob',blob])+'\n'; // already audited as strict compact JSONL
        if (barrier) { const once=barrier; barrier=null; await once(); }
        return {blob,content};
      },
      async compareAndSwap(blob,content) {
        assert.equal(blob,git(['rev-parse',base+':'+file]));
        const next = commit(base,content);
        try {
          await promisify(execFile)('git',['update-ref',ref,next,base],{cwd,env});
        } catch (e) {
          if (head() === base) throw e; // only an observed tip conflict is retryable
          stats.conflicts++;
          return {status:'conflict'};
        }
        stats.writes++;
        return loseReply ? {status:'unknown'} : {status:'committed',commit:next};
      }
    };
  }
  return {pin,adapter,stats,commit,check};
}
function latch(count) {
  let release;
  const ready = new Promise(resolve => { release = resolve; });
  return () => { if (--count === 0) release(); return ready; };
}

for (const identical of [false,true]) {
  test(identical?'six identical claims deduplicate':'six competing claim IDs serialize', async t => {
    const r = repo(t), barrier = latch(6);
    const results = await Promise.allSettled(Array.from({length:6},(_,i) =>
      appendCAS(r.adapter({barrier}),replay,identical ? claim : {...claim,claim:hash(String(i))})));
    assert.equal(results.filter(x=>x.value?.status==='COMMITTED').length,1);
    assert.equal(results.filter(x=>identical ? x.value?.status==='ALREADY_RECORDED'
      : x.reason?.message==='claim denied').length,5);
    assert.deepEqual(r.stats,{writes:1,conflicts:5});
    assert.deepEqual(r.check().states,['claimed']);
  });
}
test('distinct submissions rebase on a verified append, preserving all three jobs',async t=>{
  const r=repo(t), barrier=latch(2);
  const results=await Promise.all(['x','y'].map(k=>appendCAS(r.adapter({barrier}),replay,
    {...s,id:hash(k),request:hash('q'+k)})));
  assert.ok(results.every(x=>x.status==='COMMITTED'));
  assert.deepEqual(r.stats,{writes:2,conflicts:1});
  assert.equal(r.check().events,3);
});
test('lost reply after commit: reopen, deduplicate, keep unbound claim blocked',async t=>{
  const r=repo(t);
  await assert.rejects(appendCAS(r.adapter({loseReply:true}),replay,claim),/unknown write outcome/);
  assert.equal((await appendCAS(r.adapter(),replay,claim)).status,'ALREADY_RECORDED');
  await assert.rejects(appendCAS(r.adapter(),replay,retry),/retry denied/);
  assert.equal(r.stats.writes,1);
  assert.deepEqual(r.check().states,['claimed']);
});
test('synthetic provider cancellation: reconcile, retry, reject old claim and old run',async t=>{
  const r=repo(t);
  const add=event=>appendCAS(r.adapter(),replay,event);
  await add(claim); await add(bind);
  const job = {id,...replay(decodeLedger((await r.adapter().read()).content))[id]};
  const expected={repository:'josxtm/FM1-USB-MULTIBOOT-',branch:'test/fm1-r01-live-ledger',
    workflow:'.github/workflows/fm1-r01-live-ledger.yml',actor:'javiermansoloredo',dispatch_commit:'2'.repeat(40)};
  const provider={repository:expected.repository,head_branch:expected.branch,path:expected.workflow,
    actor:expected.actor,head_sha:expected.dispatch_commit,event:'push',id:111,run_attempt:1,
    status:'completed',conclusion:'cancelled'};
  assert.throws(()=>terminalEvent(job,expected,{provider:{...provider,status:'in_progress'}}),/still running/);
  await add(terminalEvent(job,expected,{provider})); await add(retry);
  await assert.rejects(add({...claim,attempt:2}),/claim denied/);
  const next={...claim,claim:hash('next'),attempt:2};
  await add(next);
  await assert.rejects(add({...bind,attempt:2,claim:next.claim}),/run binding denied/);
  await add({...bind,attempt:2,claim:next.claim,run:222});
  assert.equal((await add(claim)).status,'ALREADY_RECORDED');
  assert.equal(r.stats.writes,6);
  assert.deepEqual(r.check().states,['running']);
});
test('deny rollback, prefix rewrite, batch append and transient policy change',t=>{
  const {check,commit,pin}=repo(t);
  const prefix=line(s)+line(claim);
  const a=commit(pin.commit,prefix);
  const cases=[
    [commit(a,line(s)),/expected one append/],
    [commit(pin.commit,line({...s,id:hash('other')})),/expected one append/],
    [commit(pin.commit,prefix+line(bind)),/expected one append/],
    [commit(commit(pin.commit,prefix,'changed'),prefix+line(bind)),/unexpected tree change/],
    [commit(null,prefix),/missing checkpoint/],
    [commit(a,prefix+line({...claim,claim:hash('other')})),/claim denied/]
  ];
  for (const [tip,error] of cases) assert.throws(()=>check(tip),error);
});
test('stop on a conflict followed by a valid but shortened snapshot',async()=>{
  let reads=0, writes=0;
  const io={read:async()=>({blob:'a'.repeat(40),content:reads++?'':line(s)}),
    compareAndSwap:async()=>{writes++;return {status:'conflict'};}};
  await assert.rejects(appendCAS(io,replay,claim),/prefix changed/);
  assert.equal(writes,1);
});
test('reject duplicate keys, blank records, truncation, noncanonical data and over-quota append',async()=>{
  for (const bad of [line(s).replace('{','{"type":"submit",'),line(s)+'\n',line(s).trimEnd(),
    line(s).replace('{','{ '),'\n']) assert.throws(()=>decodeLedger(bad));
  const content=line({data:'x'.repeat(4*1024*1024-12)});
  assert.equal(Buffer.byteLength(content),4*1024*1024);
  const io={read:async()=>({blob:'a'.repeat(40),content}),compareAndSwap:async()=>assert.fail('write')};
  await assert.rejects(appendCAS(io,()=>{},s),/capacity exceeded/);
});
test('unknown outcome without commit or malformed reply never causes automatic retry',async()=>{
  for (const result of [null,{status:'committed',commit:'bad'},{status:'unknown'}]) {
    let writes=0;
    const io={read:async()=>({blob:'a'.repeat(40),content:line(s)}),
      compareAndSwap:async()=>{writes++;return result;}};
    await assert.rejects(appendCAS(io,replay,claim),/unknown write outcome/);
    assert.equal(writes,1);
  }
});

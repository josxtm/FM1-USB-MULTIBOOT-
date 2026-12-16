// Read-only fixture, pinned history and compatibility check. Requires a full local checkout.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { audit, R01 } from './audit_execution_ledger.mjs';
import { decodeLedger } from './execution_ledger_cas.mjs';
import { replay } from './execution_ledger.mjs';

const cwd = process.cwd();
const git = (...args) => execFileSync('git',['--no-replace-objects','--no-lazy-fetch',...args],{cwd});
const blob = (commit,path) => git('cat-file','blob',commit+':'+path);
const gitId = bytes => createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
const h = s => createHash('sha256').update('OPT-CJ-ACCESS-005 offline test only '+s).digest('hex');
const base = '7c4341d24bcd352a47817a4388d4bf32b0e926cb';
const dir = 'fm1-practice/knowledge-base/emulator/headless/';
const old = blob(base,dir+'execution_ledger.mjs');
const oldBlob = '4f3797dc88d49bcff5409a4f968702958e594c96';
assert.equal(gitId(old),oldBlob);
const candidate = gitId(readFileSync(new URL('./execution_ledger.mjs',import.meta.url)));
assert.equal(candidate,'fc64d56ebd54a416b15975f4b3ebefe49343dc14');
// Only load the exact public baseline whose bytes were checked above.
const prior = await import('data:text/javascript;base64,'+old.toString('base64'));
const history = audit(cwd,R01,R01.commit);
const events = decodeLedger(blob(R01.commit,R01.file).toString('utf8'));
assert.deepEqual(history.states,['verified','verified']);
assert.equal(events.length,8);
for (let n=0;n<=events.length;n++)
  assert.deepEqual(replay(events.slice(0,n)),prior.replay(events.slice(0,n)));
const probe = blob(R01.commit,dir+'probe_r01_live_ledger.py');
const workflow = blob(R01.commit,'.github/workflows/fm1-r01-live-ledger.yml');
assert.equal(gitId(workflow),'67ab9a2370bc00445ab10addb97cca608bf47286');
assert.equal(gitId(probe),'7b1a70d9dfe1c184d49bb7b0798f93a6079f1f02');
assert.ok(workflow.includes(gitId(probe)) && probe.includes(oldBlob) && probe.includes('j.attempt!==1'));

// Two candidate commits from a common parent. Only B is reachable here.
// Recompute the alternative claim even if the losing object has been pruned.
const checkpoint = {commit:'9027c18037d913aada1d31323acf96d376799a54',
  file:dir+'evidence/OPT-CJ-ACCESS-005/git-ref-fixture.jsonl',
  sha256:'c3488e00ddffe3e23e4b7d46dc0648d70cf45c676f44ba966766afbdba51a2de'};
const fixture = audit(cwd,checkpoint,'5f85cacb48b3fca520f4f3332920880022fe56a9');
const pair = decodeLedger(blob(fixture.tip,checkpoint.file).toString('utf8'));
assert.equal(fixture.appends,1);
assert.deepEqual(fixture.states,['claimed']);
assert.equal(pair[1].claim,h('b'));
const other = {...pair[1],claim:h('a')};
assert.equal(replay([pair[0],other])[pair[0].id].state,'claimed');
assert.throws(()=>replay([...pair,other]),/claim denied/);
console.log(JSON.stringify({history,matching_prefixes_including_empty:events.length+1,
  candidate,workflow:gitId(workflow),probe:gitId(probe),reducer_pinned_by_probe:oldBlob,
  candidate_live:false,fixture,second_claim_denied:true},null,2));

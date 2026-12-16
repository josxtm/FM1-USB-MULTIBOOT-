// Read-only R01 audit, never an admission or dispatch. Run in an existing checkout.
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { replay } from './execution_ledger.mjs';
import { decodeLedger } from './execution_ledger_cas.mjs';

export const R01 = Object.freeze({
  commit:'7f566ded6a043ef87ecf5f1ffc7f8527a557831d',
  file:'fm1-practice/knowledge-base/emulator/headless/live-ledger.jsonl',
  sha256:'9ac635b45453e96380d86fe09b7929c78bf77f34568bcfc98759890f2c6746f7'
});
const sha = data => createHash('sha256').update(data).digest('hex');
const check = (ok,msg) => { if (!ok) throw Error(msg); };

// Keep the trusted checkpoint outside the writer. Reject merges, rollbacks,
// other paths (including a changed-then-restored workflow), and non-appends.
export function audit(cwd, checkpoint, tip) {
  const {commit,file,sha256} = checkpoint;
  check([commit,tip].every(s => typeof s === 'string' && /^[a-f0-9]{40}$/.test(s)), 'full commit IDs required');
  const git = (...args) => execFileSync('git',['--no-replace-objects','--no-lazy-fetch',...args],{
    cwd, maxBuffer:4*1024*1024, stdio:['ignore','pipe','pipe']
  });
  const str = (...args) => git(...args).toString('utf8').trimEnd();
  const read = id => {
    check(str('cat-file','-t',id) === 'commit','expected commit');
    const entry = str('ls-tree','--full-tree',id,'--',file);
    check(entry.startsWith('100644 blob ') && entry.split('\t')[1] === file,'ledger must be a regular file');
    const bytes = git('cat-file','blob',id+':'+file);
    const content = bytes.toString('utf8');
    check(Buffer.from(content).equals(bytes),'invalid UTF-8');
    const events = decodeLedger(content);
    return {content,events,jobs:replay(events)};
  };
  let snapshot = read(commit);
  check(sha(snapshot.content) === sha256,'checkpoint mismatch');
  const path = [];
  for (let id=tip; id!==commit;) {
    check(path.length < 128,'review a fresh checkpoint');
    const parents = str('rev-list','--parents','-1',id).split(' ');
    check(parents.length === 2 && parents[0] === id,'missing checkpoint or nonlinear history');
    const parent = parents[1];
    const changed = str('diff-tree','--no-renames','--no-commit-id','--name-only','-r','-z',parent,id);
    check(changed === file+'\0','unexpected tree change');
    path.push(id);
    id = parent;
  }
  for (const id of path.reverse()) {
    const next = read(id);
    check(next.content.startsWith(snapshot.content) &&
      next.events.length === snapshot.events.length+1,'expected one append per commit');
    snapshot = next;
  }
  return {status:'HISTORY_CHECKED',tip,sha256:sha(snapshot.content),appends:path.length,
    events:snapshot.events.length,states:Object.values(snapshot.jobs).map(j=>j.state),
    dispatch_authorized:false};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    if (process.argv.length !== 3) throw Error('expected one observed commit');
    console.log(JSON.stringify(audit(process.cwd(),R01,process.argv[2])));
  } catch {
    console.error('BLOCKED_HISTORY: verify checkpoint, objects and every intervening commit');
    process.exitCode = 2;
  }
}

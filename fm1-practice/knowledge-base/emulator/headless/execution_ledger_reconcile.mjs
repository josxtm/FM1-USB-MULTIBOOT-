// Pure bounded test reconciler. The caller must obtain authentic provider and byte-readback observations. No retry or writes.
export function terminalEvent(job, expected, observation) {
  const sha=x=>typeof x==="string"&&/^[a-f0-9]{64}$/.test(x);
  const commit=x=>typeof x==="string"&&/^[a-f0-9]{40}$/.test(x);
  const check=(v,m)=>{if(!v)throw Error(m)};
  const exact=(a,b)=>a&&b&&Object.keys(a).sort().join(",")===Object.keys(b).sort().join(",")&&Object.keys(a).every(k=>a[k]===b[k]);
  check(job&&job.state==="running"&&sha(job.id)&&sha(job.claim)&&sha(job.request)&&commit(job.revision)
    &&Number.isSafeInteger(job.run)&&job.run>0&&job.run_attempt===1&&Number.isSafeInteger(job.attempt)&&job.attempt>0,"not bound");
  const p=observation.provider;
  check(expected.repository==="josxtm/FM1-USB-MULTIBOOT-"&&expected.branch==="test/fm1-r01-live-ledger"
    &&expected.workflow===".github/workflows/fm1-r01-live-ledger.yml"&&expected.actor==="javiermansoloredo"
    &&commit(expected.dispatch_commit)&&p&&p.repository===expected.repository&&p.head_branch===expected.branch
    &&p.path===expected.workflow&&p.actor===expected.actor&&p.head_sha===expected.dispatch_commit
    &&p.event==="push"&&p.id===job.run&&p.run_attempt===job.run_attempt,"provider identity mismatch");
  check(p.status==="completed","provider still running");
  const base={id:job.id,attempt:job.attempt,run:job.run,run_attempt:job.run_attempt};
  if(["failure","cancelled","timed_out"].includes(p.conclusion))
    return {type:"terminal_failure",...base,conclusion:p.conclusion};
  check(p.conclusion==="success","unknown terminal status");
  const l=observation.result,a=observation.artifact,v=observation.readback;
  check(l&&l.status==="CAPTURE_VERIFIED"&&l.source_commit===expected.dispatch_commit
    &&l.run_id===String(job.run)&&l.ledger_job===job.id&&l.ledger_claim===job.claim
    &&l.consumer_label===job.consumer&&l.request_sha256===job.request&&l.profile==="native-felucca-184"
    &&sha(expected.receipt)&&l.receipt_sha256===expected.receipt&&exact(l.capabilities,expected.capabilities),"receipt identity mismatch");
  check(a&&Number.isSafeInteger(a.id)&&a.id>0&&a.run===job.run&&a.head_sha===expected.dispatch_commit
    &&a.name==="fm1-ledger-public-capture"&&a.expired===false&&sha(a.sha256)&&Number.isSafeInteger(a.bytes)&&a.bytes>0,"artifact identity mismatch");
  check(v&&v.outer_sha256===a.sha256&&v.bytes===a.bytes&&v.crc===true&&v.manifest===true&&v.receipt===l.receipt_sha256
    &&v.request===job.request&&v.claim===job.claim&&v.job===job.id&&v.run===job.run,"readback mismatch");
  return {type:"verified",...base,receipt:l.receipt_sha256,artifact:a.sha256};
}

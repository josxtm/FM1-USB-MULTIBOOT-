// Synthetic public ledger reducer. Trusted control plane must authenticate evidence. No network, writes, credentials or deletion.
export function replay(events) {
  const fail = msg => { throw Error(msg); };
  const require = (ok,msg) => { if (!ok) fail(msg); };
  const fields = (obj,keys) => obj && typeof obj === "object" && !Array.isArray(obj) && Object.keys(obj).sort().join(",") === keys.slice().sort().join(",");
  const pin = x => typeof x === "string" && /^[a-f0-9]{64}$/.test(x);
  const number = x => Number.isSafeInteger(x) && x > 0;
  const jobs = Object.create(null);
  const runIds = new Set();
  const claimIds = new Set();
  require(Array.isArray(events) && events.length <= 10000,"invalid ledger");
  for (const e of events) {
    require(e && pin(e.id) && typeof e.type === "string","invalid event");
    if (e.type === "submit") {
      require(fields(e,["type","id","consumer","request","revision","classification"]) &&
        ["screen","fwi-001"].includes(e.consumer) && pin(e.request) &&
        typeof e.revision === "string" && /^[a-f0-9]{40}$/.test(e.revision) &&
        e.classification === "PUBLIC_SYNTHETIC_TEST","invalid submission");
      require(!jobs[e.id],"duplicate job");
      require(!Object.values(jobs).some(j=>j.consumer===e.consumer && j.request===e.request && j.revision===e.revision),"duplicate request");
      jobs[e.id]={consumer:e.consumer,request:e.request,revision:e.revision,state:"pending",attempt:1};
      continue;
    }
    const j=jobs[e.id];
    require(j && number(e.attempt) && e.attempt===j.attempt,"unknown or stale attempt");
    const common=["type","id","attempt"];
    switch(e.type) {
      case "claim":
        require(fields(e,[...common,"claim"]) && j.state==="pending" && pin(e.claim) &&
          !Object.values(jobs).some(x=>["claimed","running"].includes(x.state)) &&
          !claimIds.has(e.claim),"claim denied");
        claimIds.add(e.claim);
        j.claim=e.claim; j.state="claimed"; break;
      case "bind":
        require(fields(e,[...common,"claim","run","run_attempt","revision"]) && j.state==="claimed" &&
          e.claim===j.claim && e.revision===j.revision && number(e.run) && e.run_attempt===1 &&
          !runIds.has(e.run),"run binding denied");
        runIds.add(e.run); j.run=e.run; j.run_attempt=e.run_attempt; j.state="running"; break;
      case "verified":
        require(fields(e,[...common,"run","run_attempt","receipt","artifact"]) && j.state==="running" &&
          e.run===j.run && e.run_attempt===j.run_attempt && pin(e.receipt) && pin(e.artifact),"invalid verified result");
        j.receipt=e.receipt;j.artifact=e.artifact;j.state="verified";break;
      case "archived":
        require(fields(e,[...common,"drive","dropbox"]) && j.state==="verified" &&
          e.drive===j.artifact && e.dropbox===j.artifact,"dual readback required");
        j.state="archived";break;
      case "ack":
        require(fields(e,[...common,"consumer","request","receipt","artifact"]) && j.state==="archived" &&
          e.consumer===j.consumer && e.request===j.request && e.receipt===j.receipt && e.artifact===j.artifact,"ack mismatch");
        j.state="acknowledged";break;
      case "terminal_failure":
        require(fields(e,[...common,"run","run_attempt","conclusion"]) && j.state==="running" &&
          e.run===j.run && e.run_attempt===j.run_attempt &&
          ["failure","cancelled","timed_out"].includes(e.conclusion),"terminal proof required");
        j.state="failed";break;
      case "retry":
        require(fields(e,[...common,"approval"]) && j.state==="failed" && j.attempt<3 && pin(e.approval),"retry denied");
        j.attempt+=1;j.state="pending";delete j.claim;delete j.run;delete j.run_attempt;break;
      default: fail("unknown transition");
    }
  }
  return jobs;
}

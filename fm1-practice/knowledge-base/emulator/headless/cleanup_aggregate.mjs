// Pure synthetic aggregate gate. Trust evidence only after independent authentication. Never deletes.
export function aggregateCleanup(inventory, records) {
  const keep={status:"KEEP",delete_artifact_ids:[],delete_logs:false};
  const fields=(x,k)=>x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).sort().join(",")===k.slice().sort().join(",");
  const pin=x=>typeof x==="string"&&/^[a-f0-9]{64}$/.test(x);
  const number=x=>Number.isSafeInteger(x)&&x>0;
  if(!fields(inventory,["schema","run","run_attempt","artifact_id","artifact_sha256","terminal","requests"])||
    inventory.schema!=="fm1.cleanup.aggregate/v1"||!number(inventory.run)||!number(inventory.run_attempt)||
    !number(inventory.artifact_id)||!pin(inventory.artifact_sha256)||inventory.terminal!==true||
    !Array.isArray(inventory.requests)||inventory.requests.length<1||inventory.requests.length>64||
    !Array.isArray(records)||records.length!==inventory.requests.length)return keep;
  const keys=new Set();
  for(const item of inventory.requests){
    if(!fields(item,["consumer","request","receipt"])||!["screen","fwi-001"].includes(item.consumer)||
       !pin(item.request)||!pin(item.receipt))return keep;
    const k=item.consumer+":"+item.request;
    if(keys.has(k))return keep;keys.add(k);
    const matches=records.filter(r=>r&&r.consumer===item.consumer&&r.request===item.request);
    if(matches.length!==1)return keep;
    const r=matches[0];
    if(!fields(r,["consumer","request","receipt","run","run_attempt","artifact_id","artifact_sha256","capture_verified","drive_readback","dropbox_readback","ack_verified"])||
       r.receipt!==item.receipt||r.run!==inventory.run||r.run_attempt!==inventory.run_attempt||r.artifact_id!==inventory.artifact_id||
       r.artifact_sha256!==inventory.artifact_sha256||r.capture_verified!==true||r.drive_readback!==inventory.artifact_sha256||
       r.dropbox_readback!==inventory.artifact_sha256||r.ack_verified!==true)return keep;
  }
  return {status:"ELIGIBLE_FOR_REVIEW",delete_artifact_ids:[inventory.artifact_id],delete_logs:false};
}

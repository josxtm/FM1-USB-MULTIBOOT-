// Conditional public ledger append; only a trusted adapter may call this. No direct credentials or deletion.
export async function appendCAS(io,replay,event,max=3){
  if(!Number.isInteger(max)||max<1||max>5)throw Error("bad retry bound");
  const stable=x=>JSON.stringify(Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])));
  for(let n=0;n<max;n++){
    const current=await io.read();
    if(typeof current.blob!=="string"||!/^[a-f0-9]{40}$/.test(current.blob)||typeof current.content!=="string"||current.content.length>4*1024*1024)throw Error("invalid ledger read");
    const events=current.content.split("\n").filter(x=>x.length).map(x=>JSON.parse(x));
    replay(events);
    if(events.some(x=>stable(x)===stable(event)))return {status:"ALREADY_RECORDED",blob:current.blob};
    replay([...events,event]);
    const next=events.concat([event]).map(x=>JSON.stringify(x)).join("\n")+"\n";
    // The adapter must supply a real conditional update. Never force or rebase a claim.
    const result=await io.compareAndSwap(current.blob,next);
    if(result.status==="committed")return {status:"COMMITTED",commit:result.commit};
    if(result.status!=="conflict")throw Error("unknown write outcome; reconcile before retry");
  }
  return {status:"CONFLICT_LIMIT"};
}

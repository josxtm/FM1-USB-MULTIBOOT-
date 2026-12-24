// Pure documentary review; not imported by runtime.
export function reviewFixtures(model,sources) {
  const tests=[];
  function check(name,condition){tests.push({name,result:condition?"PASS":"FAIL"});}
  const rows=model.rows;
  const old=rows.slice(0,5),c=rows[5];
  // Read-only classification of inert fixture records, never returning an executable plan or receipt.
  function inspect(record) {
    if(!record || typeof record!=="object" || Object.keys(record).sort().join(",")!=="cap,engine,profile,subject") return "REJECT";
    const row=rows.find(x=>x.profile===record.profile&&x.engine===record.engine&&x.subject===record.subject);
    if(!row) return "REJECT";
    if(record.cap===null) return "NO_USB_AUDIO";
    if(record.cap!==row.cap || row.cap===null) return "REJECT";
    return row.audio;
  }
  const rec=(r,cap=r.cap)=>({profile:r.profile,engine:r.engine,subject:r.subject,cap});
  check("disabled model",model.status==="DISABLED_REVIEW_ONLY");
  for(const [k,v] of Object.entries(sources)) check("pinned blob "+k,v.sha===model.source_pins[k]);
  check("old producer digest predicate",sources.native.content.includes("if r['engine_sha256'] == PCM24:"));
  check("old consumer digest predicate",sources.dispatch.content.includes("if m['engine_sha256'] != PCM24:"));
  check("contract validates first",sources.native.content.includes("planned = plan(json.load(sys.stdin")&&sources.dispatch.content.includes("def dispatch(request")&&sources.dispatch.content.includes("p = plan(request)"));
  check("manifest bound to settings",sources.dispatch.content.includes("any(m.get(k) != v for k, v in expected.items())"));
  check("receipt canonical re-read",sources.dispatch.content.includes("canonical(result) != canonical(read_json(root/'receipt.json'))"));
  check("R2 trace opt-in exists",sources.patch.content.includes('var_os("FM1_USB_PCM_TRACE")')&&sources.patch.content.includes("finish_pcm_trace()"));
  check("trace artifacts verified",sources.dispatch.content.includes("raw != (out/'usb.pcm').read_bytes()")&&sources.dispatch.content.includes("wav.readframes(meta['frames']+1) != raw"));
  check("S16 legacy equality retained",sources.dispatch.content.includes("if cap == S16 and raw != (directory/'usb.raw').read_bytes():"));
  check("S24 legacy exclusion retained",sources.dispatch.content.includes("if cap == S24 and legacy['bytes'] != 0:"));
  check("candidate absent from operative registry",!sources.contract.content.includes(c.profile));
  for(const r of old){
    check("legacy "+r.profile,inspect(rec(r))===r.audio);
    check("no audio "+r.profile,inspect(rec(r,null))==="NO_USB_AUDIO");
    const wrong=r.cap==="usb.audio.in.s16le"?"usb.audio.in.s24le":"usb.audio.in.s16le";
    check("reject incompatible audio "+r.profile,inspect(rec(r,wrong))==="REJECT");
    check("reject mixed R2 digest "+r.profile,inspect({...rec(r),engine:c.engine})==="REJECT");
  }
  check("candidate review classification S16",inspect(rec(c))==="PROPOSED_TRACE_S16");
  check("candidate LCD or panel only: no audio",inspect(rec(c,null))==="NO_USB_AUDIO");
  check("candidate no S24",inspect(rec(c,"usb.audio.in.s24le"))==="REJECT");
  check("candidate no DAC substitution",inspect(rec(c,"audio.tap.s16le"))==="REJECT");
  check("candidate no stock061 fallback",inspect({...rec(c),engine:"83ce9f97758d795c629aceef2340d4816d60c78accb6bc212fc8ba86c6fa308a"})==="REJECT");
  check("candidate no batch fallback",inspect({...rec(c),engine:"e73392dda925b82f2a614a00891276733d5383f1491e042eabacaa8778c121b7"})==="REJECT");
  check("candidate no legacy fallback",inspect({...rec(c),engine:old[4].engine})==="REJECT");
  check("candidate no other firmware",inspect({...rec(c),subject:old[3].subject})==="REJECT");
  check("unknown profile",inspect({...rec(c),profile:"unknown"})==="REJECT");
  check("extra runtime flag not accepted by fixture",inspect({...rec(c),enabled:true})==="REJECT");
  check("truncated hash",inspect({...rec(c),engine:c.engine.slice(0,63)})==="REJECT");
  for(const profile of ["workbench-v14","sloop-wasm","felucca-wasm","pocket-v15"]){
    check("WASM outside this model "+profile,sources.contract.content.includes("'"+profile+"'")&&inspect({...rec(c),profile})==="REJECT");
  }
  return {suite:"R6 static evidence-label fixtures",execution:"NOT_EXECUTED",admission:"NOT_GRANTED",tests,passed:tests.filter(t=>t.result==="PASS").length,total:tests.length};
}

export function checkPins(model, contract, proposal) {
  const tests=[];
  const check=(name,condition)=>tests.push({name,result:condition?"PASS":"FAIL"});
  const p=JSON.parse(proposal.content),c=model.rows[5],old=model.rows.slice(0,5);
  check("R5 exact candidate identity",proposal.sha==="57b804c1da7d28208b394e422953d5bc61ef383f"&&p.profile===c.profile&&p.engine_sha256===c.engine&&p.subject_sha256===c.subject);
  check("R5 still disabled",p.enabled===false&&p.execution_allowed===false&&p.admission==="NOT_GRANTED"&&p.functional_evidence==="NOT_EXECUTED");
  check("R5 initial scope LCD panel only",p.capabilities_initial_validation.join(",")==="lcd.ppm,panel.input");
  check("R5 audio claim still proposed",p.capabilities_proposed.includes(c.cap)&&!p.capabilities_proposed.includes("usb.audio.in.s24le")&&p.adapter_state==="NOT_INTEGRATED");
  for(let i=0;i<old.length;i++){
    const row=old[i],kind=i<3?"NATIVE":"PCM24",subject=["FELUCCA","V15","TETHER","V15","FELUCCA"][i];
    const l=contract.content;
    check("original registry "+row.profile,
      l.includes(kind+" = '"+row.engine+"'")&&l.includes(subject+" = '"+row.subject+"'")&&
      l.includes("'"+row.profile+"': profile('FULL_SYSTEM', "+kind+", "+subject+", 'FWSC', '"+(i<3?"native-shot":"native-trace")+"'"));
  }
  return tests;
}

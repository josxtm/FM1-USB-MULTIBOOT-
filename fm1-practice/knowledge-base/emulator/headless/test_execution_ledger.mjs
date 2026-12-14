import { replay } from './execution_ledger.mjs';
function testReplay(replay) {
  const a="a".repeat(64),b="b".repeat(64),c="c".repeat(64),d="d".repeat(64),e="e".repeat(64),f="f".repeat(64),rev="1".repeat(40);
  const s={type:"submit",id:a,consumer:"screen",request:b,revision:rev,classification:"PUBLIC_SYNTHETIC_TEST"};
  const s2={...s,id:f,consumer:"fwi-001"};
  const claim={type:"claim",id:a,attempt:1,claim:c};
  const bind={type:"bind",id:a,attempt:1,claim:c,run:101,run_attempt:1,revision:rev};
  const v={type:"verified",id:a,attempt:1,run:101,run_attempt:1,receipt:d,artifact:e};
  const archive={type:"archived",id:a,attempt:1,drive:e,dropbox:e};
  const ack={type:"ack",id:a,attempt:1,consumer:"screen",request:b,receipt:d,artifact:e};
  const failure={type:"terminal_failure",id:a,attempt:1,run:101,run_attempt:1,conclusion:"cancelled"};
  const retry={type:"retry",id:a,attempt:1,approval:f};
  const ok=(name,events,state,attempt=1)=>{const j=replay(events)[a];if(j.state!==state||j.attempt!==attempt)throw Error(name);return name};
  const no=(name,events)=>{try{replay(events)}catch{return name}throw Error("accepted "+name)};
  return [
    ok("full lifecycle",[s,claim,bind,v,archive,ack],"acknowledged"),
    no("duplicate ID",[s,s]),no("duplicate request",[s,{...s,id:f}]),
    no("private class",[{...s,classification:"PRIVATE"}]),
    no("unexpected field",[{...s,raw:"synthetic"}]),
    no("parallel claim",[s,s2,claim,{...claim,id:f,claim:d}]),
    no("wrong revision",[s,claim,{...bind,revision:"2".repeat(40)}]),
    no("wrong run",[s,claim,bind,{...v,run:102}]),
    no("missing replica",[s,claim,bind,v,{...archive,dropbox:null}]),
    no("wrong acknowledgement",[s,claim,bind,v,archive,{...ack,consumer:"fwi-001"}]),
    no("retry while live",[s,claim,bind,retry]),
    no("retry ambiguous claim",[s,claim,retry]),
    ok("terminal retry",[s,claim,bind,failure,retry],"pending",2),
    no("stale worker",[s,claim,bind,failure,retry,v]),
    no("reuse run",[s,claim,bind,failure,retry,{...claim,attempt:2,claim:f},{...bind,attempt:2,claim:f}]),
    no("ack before archive",[s,claim,bind,v,ack]),
    no("unverified archive",[s,claim,bind,archive])
  ];
}
console.log(JSON.stringify({passed:testReplay(replay)}));

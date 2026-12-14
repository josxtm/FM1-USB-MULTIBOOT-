/** Internal batch worker. Reads only staged, hash-pinned local inputs; no host peripheral bridges. */
import {readFileSync, writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {join} from "node:path";
const sha = data => createHash("sha256").update(data).digest("hex");
const [input, output] = process.argv.slice(2);
const req = JSON.parse(readFileSync(join(input,"request.json"),"utf8"));
const bytes = readFileSync(join(input,"engine.wasm"));
if (req.engine_sha256 !== sha(bytes)) throw Error("engine digest mismatch");
const profile = req.profile;
const rate = 44100, lcdBytes = 240*240*2, quantum = 128;
const host = {"workbench-v14":"official","sloop-wasm":"sloop","felucca-wasm":"felucca"};
function pocketFactory(wasm, firmware) {
  const mod = new WebAssembly.Module(wasm);
  const imports = WebAssembly.Module.imports(mod);
  if (imports.length!==1 || imports[0].module!=="env" ||
      imports[0].name!=="fm1_jit_compile" || imports[0].kind!=="function") throw Error("unknown Pocket imports");
  return function create(flash) {
    // No OS/USB bindings. Fail closed if the guest asks the host to compile JIT code.
    const e=new WebAssembly.Instance(mod,{env:{fm1_jit_compile:()=>{throw Error("JIT forbidden");}}}).exports;
    e.fm1_jit(0,0);
    const mem=(p,n)=> {
      if (!Number.isSafeInteger(p)||p<=0||!Number.isSafeInteger(n)||n<0||p+n>e.memory.buffer.byteLength)
        throw Error("Pocket ABI range");
      return new Uint8Array(e.memory.buffer,p,n);
    };
    const copy=b=>{const p=e.fm1_alloc(b.length);mem(p,b.length).set(b);return p;};
    if(e.fm1_boot_fwsc(copy(firmware),firmware.length,0,0,240)!==0)
      throw Error("Pocket rejected FWSC");
    const length=e.fm1_flash_len();
    if(length!==1048576) throw Error("unexpected Pocket flash size");
    if(flash){
      if(flash.length!==length)throw Error("unexpected Pocket snapshot size");
      const baseline=mem(e.fm1_flash(),length).slice(), sectors=[];
      for(let offset=0;offset<length;offset+=4096){
        const prev=baseline.subarray(offset,offset+4096), next=flash.subarray(offset,offset+4096);
        if(next.some((byte,i)=>byte!==prev[i]))sectors.push([offset,next]);
      }
      if(sectors.length){
        const records=new Uint8Array(sectors.length*4100),view=new DataView(records.buffer);
        sectors.forEach(([offset,data],i)=>{view.setUint32(i*4100,offset,true);records.set(data,i*4100+4);});
        if(e.fm1_flash_restore(copy(records),records.length)!==0) throw Error("Pocket rejected flash sector delta");
      }
    }
    return {
      state:()=>({virtualMs:e.fm1_ms(),frameRevision:e.fm1_lcd_revision(),flashRevision:e.fm1_flash_revision(),memoryBytes:e.memory.buffer.byteLength}),
      lcd:()=>mem(e.fm1_lcd(),lcdBytes).slice(),flash:()=>{if(e.fm1_flash_busy())throw Error("Pocket flash write still busy");return mem(e.fm1_flash(),length).slice();},
      button:(i,d)=>e.fm1_key(i,+d),key:(i,d)=>e.fm1_key(14+i,+d),
      encoder:(i,d)=>e.fm1_enc(i,d),midi:msg=>{for(const b of msg)e.fm1_midi(b);},
      render:()=>{
        const before=e.fm1_ms(),n=e.fm1_render(quantum,4800000);
        if(e.fm1_halted()||n<0||n>quantum||(!n&&e.fm1_ms()<=before))
          throw Error("Pocket halted or did not progress");
        if(!n)return new Uint8Array();
        const L=new DataView(mem(e.fm1_out_l(),n*4).buffer,e.fm1_out_l(),n*4);
        const R=new DataView(mem(e.fm1_out_r(),n*4).buffer,e.fm1_out_r(),n*4);
        const data=new Uint8Array(n*8),view=new DataView(data.buffer);
        for(let i=0;i<n;i++){view.setFloat32(i*8,L.getFloat32(i*4,true),true);view.setFloat32(i*8+4,R.getFloat32(i*4,true),true);}
        return data;
      }
    };
  };
}
let create, model;
if (req.mode==="HOST_WASM" && Object.hasOwn(host,profile) &&
    req.subject_kind==="APP_WASM" && req.subject_sha256===sha(bytes)) {
  const api=await import(new URL("./kit.mjs",import.meta.url));
  const module=new WebAssembly.Module(bytes);
  if(WebAssembly.Module.imports(module).length!==0)throw Error("unexpected host imports");
  create=(flash)=>{const a=api.createSession(host[profile],bytes,flash);return {...a,render:()=>a.render(1)};};
  model={mode:"HOST_WASM",timing:"44.1 kHz render clock / 128-frame quantum",midi_route:profile==="workbench-v14"?"Workbench APP/HAL MIDI":"HOST_WASM HAL USB-MIDI packet injection; no bus"};
} else if (req.mode==="FULL_SYSTEM_WASM" && profile==="pocket-v15" && req.subject_kind==="FWSC") {
  const fw=readFileSync(join(input,"subject.fwsc"));
  if(req.subject_sha256!==sha(fw)) throw Error("FWSC digest mismatch");
  create=pocketFactory(bytes,fw);
  model={mode:"FULL_SYSTEM_WASM",timing:"Pocket emulator clock / render quantum; UART queues bytes at nominal serial rate",midi_route:"virtual DIN UART"};
} else throw Error("profile/mode mismatch");
const session=create(), initial=session.state(), wants=new Set(req.capabilities);
let flash0;
if(wants.has("flash.roundtrip")) flash0=session.flash();
const pcm=[],trace=[];
let cursor=0, frames=0, pcmPeak=0, t=0;
function inject(boundary, hasFollowingQuantum){
  while(cursor<req.events.length && req.events[cursor].at_ms<=boundary) {
    const e=req.events[cursor++];
    if(e.type==="button")session.button(e.index,e.down);
    else if(e.type==="key")session.key(e.index,e.down);
    else if(e.type==="encoder")session.encoder(e.index,e.delta);
    else {
      const result=session.midi([(e.type==="note_on"?144:128)+e.channel-1,e.note,e.velocity]);
      if(typeof result==="number"&&result!==0)throw Error("MIDI rejected");
    }
    trace.push({index:cursor-1,type:e.type,requested_ms:e.at_ms,applied_ms:boundary,has_following_quantum:hasFollowingQuantum});
  }
}
for(let n=0;t<req.duration_ms;n++){
  if(n>=5000)throw Error("render quota exceeded");
  inject(t,true);
  const pcmBlock=session.render();
  if(pcmBlock.length%8!==0||pcmBlock.length>quantum*8)throw Error("invalid PCM block");
  frames+=pcmBlock.length/8;
  if(frames>445000)throw Error("PCM quota exceeded");
  const v=new DataView(pcmBlock.buffer,pcmBlock.byteOffset,pcmBlock.byteLength);
  for(let i=0;i<v.byteLength;i+=4){const x=v.getFloat32(i,true);if(!Number.isFinite(x))throw Error("non-finite sample");pcmPeak=Math.max(pcmPeak,Math.abs(x));}
  if(wants.has("audio.tap.f32le"))pcm.push(pcmBlock);
  t=session.state().virtualMs;
}
inject(t,false);
if(cursor!==req.events.length)throw Error("events not dispatched");
const final=session.state(), lcd=session.lcd();
if(lcd.byteLength!==lcdBytes)throw Error("invalid LCD geometry");
const view=new DataView(lcd.buffer,lcd.byteOffset,lcd.byteLength);
let nonuniform=false;for(let i=2;i<lcdBytes;i+=2){if(view.getUint16(i,true)!==view.getUint16(0,true)){nonuniform=true;break;}}
const artifact=(name,data)=>{writeFileSync(join(output,name),data,{mode:0o600,flag:"wx"});return {path:name,bytes:data.length,sha256:sha(data)};};
const results={};
if(wants.has("lcd.rgb565.native")||wants.has("lcd.frame")){
  const item={status:"CAPTURE_VERIFIED",artifact:artifact("lcd.rgb565le",lcd),width:240,height:240,format:"RGB565LE",nonuniform,revision:final.frameRevision};
  for(const name of ["lcd.rgb565.native","lcd.frame"])if(wants.has(name))results[name]=item;
}
if(wants.has("audio.tap.f32le")){
  if(frames===0)throw Error("no digital PCM rendered");
  results["audio.tap.f32le"]={status:"CAPTURE_VERIFIED",artifact:artifact("tap.stereo.f32le",Buffer.concat(pcm)),rate_hz:rate,channels:2,frames,peak:pcmPeak,tap:"digital render, not USB or analog output"};
}
for(const [cap, panel] of [["panel.input",true],["midi.virtual.input",false]])if(wants.has(cap)){
  const events=trace.filter(x=>["button","key","encoder"].includes(x.type)===panel);
  results[cap]={status:events.length?"DISPATCHED":"NOT_EXERCISED",events,route:panel?"virtual panel":model.midi_route,limitation:"dispatch is not a response oracle"};
}
if(wants.has("boot.observed")){
  if(!nonuniform||!frames||!final.frameRevision)throw Error("boot smoke did not observe LCD and frames");
  results["boot.observed"]={status:"OBSERVED",frames,lcd_revision:final.frameRevision};
}
if(flash0){
  const flash=session.flash(), peer=create(flash);
  if(sha(peer.flash())!==sha(flash))throw Error("flash image restore mismatch");
  results["flash.roundtrip"]={status:"RESTORE_VERIFIED",bytes:flash.length,
    before_sha256:sha(flash0),after_sha256:sha(flash),changed:sha(flash)!==sha(flash0),
    before_revision:initial.flashRevision,after_revision:final.flashRevision,
    limitation:"fresh instance restores exact bytes; no claim of semantic project compatibility"};
}
console.log(JSON.stringify({profile,mode:model.mode,engine_sha256:req.engine_sha256,
  subject_sha256:req.subject_sha256,virtual_ms:t,timing:model.timing,memory_bytes:final.memoryBytes,results}));

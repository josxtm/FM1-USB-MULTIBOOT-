import fs from 'node:fs';
import crypto from 'node:crypto';
const [file,out] = process.argv.slice(2);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const bytes=fs.readFileSync(file), pin='d4a73d499656b319d1cd88fd9b0fe2f5adc719cce3da59a6ad22e26f5d8b4f3b';
if(sha(bytes)!==pin)throw Error('wrong SCREEN wasm');
const mod=new WebAssembly.Module(bytes);if(WebAssembly.Module.imports(mod).length)throw Error('unexpected imports');
function capture(note){
 const e=new WebAssembly.Instance(mod).exports;e._initialize();e.web_nor_erase();e.web_master(700);e.web_boot();
 for(let i=0;i<1024;i++)e.web_render(128);
 const rate=e.web_sample_rate(), out=Buffer.alloc(44160*8);if(rate!==44100)throw Error('rate');
 let peak=0,sum=0;
 for(let i=0;i<345;i++){
  if(note!==null&&i===16)e.web_midi(0x90,note,100);
  if(note!==null&&i===220)e.web_midi(0x80,note,0);
  e.web_render(128);
  const l=new Float32Array(e.memory.buffer,e.web_out_l(),128),r=new Float32Array(e.memory.buffer,e.web_out_r(),128);
  for(let j=0;j<128;j++){for(let c=0;c<2;c++){let x=c?r[j]:l[j];if(!Number.isFinite(x)||Math.abs(x)>1)throw Error('sample range');out.writeFloatLE(x,(i*128+j)*8+c*4);peak=Math.max(peak,Math.abs(x));sum+=x*x;}}
 }
 return {data:out,peak,rms:Math.sqrt(sum/(44160*2)),sha256:sha(out),rate,frames:44160,draws:e.web_screen_draws()};
}
const report={schema:'zoom.l6.screen-wasm.diagnostic/v1',wasm:pin,profile:'SCREEN comp.034 HOST_WASM (not registered native FWSC)',captures:{}};
fs.mkdirSync(out,{mode:0o700});
for(const [name,note] of [['quiet',null],['note48',48],['note67',67]]){const {data,...r}=capture(note);const repeat=capture(note);if(sha(data)!==repeat.sha256)throw Error('nondeterministic');fs.writeFileSync(`${out}/${name}.f32`,data,{flag:'wx',mode:0o600});report.captures[name]={...r,note,repeat_equal:true};}
if(report.captures.note48.rms<=Math.max(.00001,report.captures.quiet.rms*10)||report.captures.note67.rms<=Math.max(.00001,report.captures.quiet.rms*10)||report.captures.note48.sha256===report.captures.note67.sha256)throw Error('no distinct note response');
fs.writeFileSync(`${out}/report.json`,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));

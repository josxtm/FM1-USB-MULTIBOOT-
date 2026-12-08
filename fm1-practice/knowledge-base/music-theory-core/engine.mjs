// Pure ES module; pass the parsed catalogue explicitly. No I/O or globals.
function integer(n,lo,hi) { if (!Number.isSafeInteger(n)||n<lo||n>hi) throw new RangeError('Expected integer '+lo+'..'+hi); return n; }
export function pitchClasses(notes) { return [...new Set(Array.from(notes,n=>((integer(n,-Number.MAX_SAFE_INTEGER,Number.MAX_SAFE_INTEGER)%12)+12)%12))].sort((a,b)=>a-b); }
export function transpose(entry,root) { integer(root,0,11); return pitchClasses(entry.semitones.map(n=>root+n)); }
export function voicing(entry,root,inversion=0,base=60,closeScale=false) {
  integer(root,0,11); integer(base,0,127); integer(inversion,0,entry.semitones.length-1);
  if(base%12||(closeScale&&(!entry.id.startsWith('scale-')||inversion))) throw new RangeError('Base must be C; scale closure only in root position');
  const notes=entry.semitones.map(n=>base+root+n);
  for(let i=0;i<inversion;i++){let x=notes.shift()+12;while(x<=notes[notes.length-1])x+=12;notes.push(x);}
  if(closeScale)notes.push(base+root+12);
  return notes.map(n=>integer(n,0,127));
}
export function recognize(catalog,notes,kind='chords',mode='exact') {
  if(!['chords','scales'].includes(kind)||!['exact','contains'].includes(mode)) throw new RangeError('Unknown kind or mode');
  const selected=pitchClasses(notes),out=[];if(!selected.length)return out;
  for(const entry of catalog[kind])for(let root=0;root<12;root++){
    const pcs=transpose(entry,root);
    if(selected.every(n=>pcs.includes(n))&&(mode==='contains'||selected.length===pcs.length))out.push({id:entry.id,root,missing:pcs.length-selected.length});
  }
  return out.sort((a,b)=>a.missing-b.missing||a.root-b.root||(a.id<b.id?-1:a.id>b.id?1:0));
}

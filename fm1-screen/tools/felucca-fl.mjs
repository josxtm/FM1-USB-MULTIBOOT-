// SPDX-License-Identifier: GPL-3.0-only
// Felucca v1.8.4 EDITOR_PROTOCOL.md; offline only, no transport.
export function decodeFL(input) {
  const raw = Array.from(input);
  if (!raw.every(x => Number.isInteger(x) && x >= 0 && x <= 255)) throw new Error('Invalid byte');
  const b = Uint8Array.from(raw);
  if (b.length < 6 || b[0] !== 0xf0 || b[1] !== 0x7d ||
      b[2] !== 0x46 || b[3] !== 0x4c || b.at(-1) !== 0xf7 ||
      b.subarray(1,-1).some(x => x > 127)) throw new Error('Invalid FL frame');
  return {command:b[4], payload:b.slice(5,-1)};
}
export function v14(lo, hi) {
  if (![lo,hi].every(x => Number.isInteger(x) && x >= 0 && x <= 127))
    throw new Error('Invalid 7-bit value');
  return lo + 128*hi - 8192;
}
export function decodeChanged(input) {
  const {command,payload:p} = decodeFL(input);
  if (command !== 23 || p.length !== 4) throw new Error('Invalid CHANGED');
  return {scope:p[0], id:p[1], value:v14(p[2],p[3])};
}
export function decodeDump(input, parameterCount, globalCount) {
  const {command,payload:p} = decodeFL(input);
  if (![parameterCount,globalCount].every(x => Number.isInteger(x) && x>=0 && x<=127) ||
      command !== 4 || p.length !== 2+2*(parameterCount+globalCount))
    throw new Error('Invalid DUMP length/count');
  const values = Array.from({length:parameterCount+globalCount},(_,i)=>v14(p[2+2*i],p[3+2*i]));
  return {engine:p[0],preset:p[1],parameters:values.slice(0,parameterCount),globals:values.slice(parameterCount)};
}

export function decodeTrack(input) {
  const {command,payload:p} = decodeFL(input);
  const [selected,count] = p;
  if (command !== 27 || !count || selected >= count || p.length !== 2+6*count)
    throw new Error('Invalid TRACK');
  const tracks = Array.from({length:count},(_,i)=>{
    const [engine,preset,lo,hi,mute,armed] = p.slice(2+6*i,8+6*i);
    if (mute > 1 || armed > 1) throw new Error('Invalid TRACK flags');
    return {engine,preset,level:v14(lo,hi),mute:!!mute,armed:!!armed};
  });
  return {selected,tracks};
}
// INFO prefix only. Preserve the variable capability tail verbatim.
export function decodeInfo(input) {
  const {command,payload:p} = decodeFL(input);
  if (command !== 1) throw new Error('Invalid INFO command');
  let i=0;
  function str() {
    const end=p.indexOf(0,i);
    if(end<0) throw new Error('Unterminated INFO string');
    const value=String.fromCharCode(...p.slice(i,end)); i=end+1; return value;
  }
  const version=str();
  if (!version || i+5>p.length) throw new Error('Truncated INFO');
  const [engineCount,parameterCount,globalCount,stepCount,engineParameterStart]=p.slice(i,i+5); i+=5;
  if (!engineCount || !parameterCount || engineParameterStart>parameterCount) throw new Error('Invalid INFO counts');
  const engineNames=Array.from({length:engineCount},str);
  return {version,engineCount,parameterCount,globalCount,stepCount,engineParameterStart,engineNames,tail:p.slice(i)};
}

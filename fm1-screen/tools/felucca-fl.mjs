// SPDX-License-Identifier: GPL-3.0-only
// Felucca v1.8.4 EDITOR_PROTOCOL.md; offline only, no transport.
export function decodeFL(input) {
  const b = Uint8Array.from(input);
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

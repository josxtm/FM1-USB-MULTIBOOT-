// SPDX-License-Identifier: GPL-3.0-only
// FMA1 reader for ANALIZER Journal.kt at 297b96d89bb8fc520a847f972494089b6ad098f0.
// Offline only. No transport, commands, signing, or renderer.
import {createHash} from 'node:crypto';
import {inspectCapture} from './felucca-fl-evidence.mjs';

export function inspectFma1(input) {
  if (!(input instanceof Uint8Array) || input.length < 4 || input.length > 16*1024*1024)
    throw Error('Invalid FMA1 size');
  const bytes = Buffer.from(input);
  if (bytes.toString('ascii',0,4) !== 'FMA1') throw Error('Invalid FMA1 magic');
  let offset=4, last=0n, partial=null, discarding=false, sourceRecords=0;
  let rxBytes=0, txBytes=0, ignoredMidiBytes=0, otherSysEx=0, marks=0, gaps=0;
  const records=[];
  function emit(kind, extra={}) {
    if(records.length>=10000) throw Error('Derived record limit');
    records.push({seq:records.length,monotonicUs:Number(last/1000n),kind,...extra});
  }
  function boundary(kind='gap') {
    partial=null; discarding=false; emit(kind);
  }
  while(offset<bytes.length) {
    if(++sourceRecords>1000000 || offset+11>bytes.length) throw Error('Truncated or oversized FMA1 journal');
    const direction=bytes[offset], nanos=bytes.readBigInt64BE(offset+1), n=bytes.readUInt16BE(offset+9);
    offset+=11;
    if(direction>3 || nanos<last || nanos>604800000000000n || n>4096 || offset+n>bytes.length)
      throw Error('Invalid FMA1 record');
    last=nanos;
    const chunk=bytes.subarray(offset,offset+n); offset+=n;
    if(direction===2) { gaps++; boundary(); continue; }
    // A MARK is free text. Treat it as a conservative boundary, not a decoded event.
    if(direction===3) { marks++; boundary(); continue; }
    if(direction===1) {
      txBytes+=n;
      partial=null; discarding=false;
      emit('frame',{direction:'tx',bytes:[]}); // opaque observed TX, never replay
      continue;
    }
    rxBytes+=n;
    for(const b of chunk) {
      // MIDI realtime may interrupt SysEx without changing the enclosing frame.
      if(b>=0xf8) { ignoredMidiBytes++; continue; }
      if(b===0xf0) {
        if(partial!==null || discarding) boundary();
        partial=[b]; discarding=false; continue;
      }
      if(b===0xf7) {
        if(partial!==null) {
          partial.push(b);
          if(partial.length>=4 && partial[1]===0x7d && partial[2]===0x46 && partial[3]===0x4c)
            emit('frame',{direction:'rx',bytes:partial});
          else otherSysEx++;
        } else if(!discarding) boundary();
        partial=null; discarding=false; continue;
      }
      if(b>=0x80) {
        if(partial!==null || discarding) boundary();
        ignoredMidiBytes++; continue;
      }
      if(partial!==null) {
        if(partial.length>=663) {
          boundary('overflow'); discarding=true;
        } else partial.push(b);
      } else ignoredMidiBytes++;
    }
  }
  if(partial!==null || discarding) boundary();
  const report=inspectCapture({schema:1,records});
  return {...report, sourceFormat:'ANALIZER-FMA1', sourceSha256:createHash('sha256').update(bytes).digest('hex'),
    sourceRecords, rxBytes, txBytes, ignoredMidiBytes, otherSysEx, marks, gaps,
    timestampBasis:'journal completion record; microseconds truncated from ns',
    sequenceBasis:'derived order, not device sequence', captureOriginVerified:false};
}

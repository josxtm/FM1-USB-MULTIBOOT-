// SPDX-License-Identifier: GPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {inspectFma1} from './felucca-fl-fma1.mjs';
import {info,track,dump,frame} from './fixtures/felucca-184.mjs';
function journal(...rows) {
  return Buffer.concat([Buffer.from('FMA1'),...rows.map(([direction,nanos,bytes])=>{
    const header=Buffer.alloc(11);
    header.writeUInt8(direction); header.writeBigInt64BE(BigInt(nanos),1);
    header.writeUInt16BE(bytes.length,9); return Buffer.concat([header,Buffer.from(bytes)]);
  })]);
}
test('fragmented FL with realtime and normal MIDI; no inferred LCD',()=>{
  const result=inspectFma1(journal([0,1000,info.slice(0,8)],[0,2000,[0xf8,...info.slice(8)]],
    [0,3000,[0x93,62,100,...track(),...dump()]]));
  assert.equal(result.observations[0].kind,'info');
  assert.equal(result.observations[1].kind,'track-selection-observed');
  assert.equal(result.observations[2].kind,'ambiguous-dump');
  assert.equal(result.observations[2].track,null);
  assert.equal(result.captureOriginVerified,false);
  assert.equal(result.physicalScreenKnown,false);
  assert.equal(result.transportOpened,false);
});
test('GAP clears incomplete frame and profile',()=>{
  const result=inspectFma1(journal([0,0,info],[0,1,dump().slice(0,10)],
    [2,2,[1]],[0,3,dump().slice(10)],[0,4,dump()]));
  assert.equal(result.gaps,1);
  assert.equal(result.observations.some(x=>x.kind==='ambiguous-dump'),false);
});
test('TX and free-text MARK are boundaries, not replayed',()=>{
  const result=inspectFma1(journal([0,0,info],[1,1,frame(4)],[0,2,dump()],
    [3,3,Buffer.from('disconnect')],[0,4,dump()]));
  assert.equal(result.counts.observedTx,1);
  assert.equal(result.txBytes,6);
  assert.equal(result.marks,1);
  assert.equal(result.parameterSnapshotKnown,false);
});
test('multiple frames in one fragment, including explicit TRACK_DUMP',()=>{
  const body=dump().slice(7,7+2*114);
  const result=inspectFma1(journal([0,0,[...info,...frame(29,2,0,4,...body)]]));
  assert.equal(result.observations[1].track,2);
  assert.equal(result.observations[1].globals,null);
});
test('overflow and unfinished frame invalidate, never concatenate across them',()=>{
  const result=inspectFma1(journal([0,0,info],[0,1,[0xf0,...Array(800).fill(1),0xf7]],
    [0,2,dump()],[0,3,info.slice(0,9)]));
  assert.equal(result.observations.some(x=>x.reason==='overflow'),true);
  assert.equal(result.observations.at(-1).kind,'boundary');
  assert.equal(result.physicalScreenKnown,false);
});
test('other SysEx and channel bytes do not become FL',()=>{
  const r=inspectFma1(journal([0,0,[0xf0,0x7d,0x46,0x53,0,0xf7,0x90,1,1]]));
  assert.equal(r.otherSysEx,1);
  assert.equal(r.counts.rx,0);
});
test('reject invalid magic, time, direction, size, truncation',()=>{
  assert.throws(()=>inspectFma1(Buffer.from('XXXX')),/magic/);
  assert.throws(()=>inspectFma1(journal([0,5,info],[0,4,info])),/record/);
  assert.throws(()=>inspectFma1(journal([4,0,info])),/record/);
  assert.throws(()=>inspectFma1(journal([0,0,Array(4097).fill(0)])),/record/);
  assert.throws(()=>inspectFma1(journal([0,0,info]).subarray(0,-1)),/record/);
  assert.throws(()=>inspectFma1(Buffer.from('FMA1x')),/Truncated/);
});

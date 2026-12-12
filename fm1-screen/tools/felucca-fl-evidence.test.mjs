// SPDX-License-Identifier: GPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {inspectCapture} from './felucca-fl-evidence.mjs';
import {info,track,dump,changed,frame} from './fixtures/felucca-184.mjs';
const rx = (seq, bytes) => ({seq,monotonicUs:seq*100,kind:'frame',direction:'rx',bytes});
const check = records => inspectCapture({schema:1,records});
test('DUMP remains ambiguous even after TRACK',()=>{
  const result=check([rx(0,info),rx(1,track()),rx(2,dump())]);
  assert.equal(result.observations.at(-1).track,null);
  assert.equal(result.observations.at(-1).kind,'ambiguous-dump');
  assert.equal(result.parameterSnapshotKnown,false);
  assert.equal(result.liveSynchronized,false);
  assert.equal(result.rendererInvoked,false);
});
test('TRACK_DUMP reports explicit track only, not globals or live state',()=>{
  const body=dump().slice(7,7+2*114);
  const result=check([rx(0,info),rx(1,frame(29,2,0,4,...body))]);
  const last=result.observations.at(-1);
  assert.equal(last.track,2); assert.equal(last.parameters.length,114);
  assert.equal(last.parameters[0],104); assert.equal(last.globals,null);
  assert.equal(result.captureOriginVerified,false);
});
test('gap and reconnect clear profile; no attribution of stale DUMP',()=>{
  const result=check([rx(0,info),rx(2,dump()),{seq:3,monotonicUs:300,kind:'reconnect'},rx(4,dump())]);
  assert.equal(result.counts.gaps,1);
  assert.equal(result.counts.boundaries,1);
  assert.equal(result.counts.malformed,2);
  assert.equal(result.observations.some(x=>x.kind==='ambiguous-dump'),false);
});
test('push increments observation epoch but never applies parameter state',()=>{
  const result=check([rx(0,info),rx(1,track()),rx(2,dump()),rx(3,changed),rx(4,dump())]);
  assert.equal(result.observations[3].kind,'push-observed');
  assert.equal(result.observations[4].track,null);
  assert.equal(result.parameterSnapshotKnown,false);
});
test('external TX is recorded but never replayed',()=>{
  const result=check([rx(0,info),{...rx(1,frame(4)),direction:'tx'},rx(2,dump())]);
  assert.equal(result.counts.observedTx,1);
  assert.equal(result.transportOpened,false);
  assert.equal(result.counts.malformed,1);
});
test('reject duplicate/reordered sequence, malformed record and nonmonotonic clock',()=>{
  assert.throws(()=>check([rx(1,info),rx(1,info)]),/reordered/);
  assert.throws(()=>check([rx(2,info),rx(1,info)]),/reordered/);
  assert.throws(()=>check([rx(1,info),{...rx(2,info),monotonicUs:0}]),/Nonmonotonic/);
  assert.throws(()=>check([{...rx(0,info),direction:'unknown'}]),/direction/);
  assert.throws(()=>inspectCapture({schema:2,records:[]}),/envelope/);
});
test('malformed FL clears profile, including truncated and out-of-range bytes',()=>{
  const result=check([rx(0,info),rx(1,[240,125,70,76,23,255,247]),rx(2,dump())]);
  assert.equal(result.counts.malformed,2);
  assert.equal(result.physicalScreenKnown,false);
});

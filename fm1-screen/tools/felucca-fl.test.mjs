import {test} from 'node:test';
import assert from 'node:assert/strict';
import {decodeFL,v14,decodeChanged,decodeDump,decodeTrack,decodeInfo} from './felucca-fl.mjs';
const frame=(cmd,...p)=>[240,125,70,76,cmd,...p,247];
test('signed boundaries',()=>{assert.equal(v14(0,0),-8192);assert.equal(v14(0,64),0);assert.equal(v14(127,127),8191);assert.throws(()=>v14(128,0));});
test('strict framing',()=>{for(const b of [[],frame(1,128),frame(1,256),frame(1,-1),[240,125,70,83,1,247],frame(1).slice(0,-1)])assert.throws(()=>decodeFL(b));});
test('changed and dump',()=>{assert.deepEqual(decodeChanged(frame(23,0,2,0,64)),{scope:0,id:2,value:0});assert.deepEqual(decodeDump(frame(4,1,2,0,0,127,127),1,1),{engine:1,preset:2,parameters:[-8192],globals:[8191]});assert.throws(()=>decodeDump(frame(4,1,2),1,1));});
test('track',()=>{assert.deepEqual(decodeTrack(frame(27,0,1,2,3,0,64,1,0)),{selected:0,tracks:[{engine:2,preset:3,level:0,mute:true,armed:false}]});assert.throws(()=>decodeTrack(frame(27,1,1,2,3,0,64,1,0)));assert.throws(()=>decodeTrack(frame(27,0,1,2,3,0,64,2,0)));});
test('info prefix and opaque tail',()=>{const p=decodeInfo(frame(1,49,46,56,46,52,0,1,114,10,16,106,65,0,4,16,85,1,0));assert.equal(p.version,'1.8.4');assert.equal(p.parameterCount,114);assert.deepEqual(p.engineNames,['A']);assert.deepEqual([...p.tail],[4,16,85,1,0]);assert.throws(()=>decodeInfo(frame(1,49)));});

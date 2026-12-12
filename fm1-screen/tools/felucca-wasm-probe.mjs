// SPDX-License-Identifier: GPL-3.0-only
// Offline probe based on Felucca v1.8.4 web/emu/worklet.js.
// No physical MIDI, no audio output, no physical instrument restart.
import { readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
const [wasmPath, output = 'felucca-frame.rgb565'] = process.argv.slice(2);
assert(wasmPath, 'Usage: node felucca-wasm-probe.mjs original.wasm [output]');
const wasm = await readFile(wasmPath);
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const module = await WebAssembly.compile(wasm);
assert.equal(WebAssembly.Module.imports(module).length, 0, 'Unexpected imports');
const instance = await WebAssembly.instantiate(module, {});
const ex = instance.exports;
for (const name of ['_initialize','web_nor_erase','web_master','web_boot','web_render','web_screen','web_screen_draws','web_sample_rate'])
  assert.equal(typeof ex[name], 'function', 'Missing export: ' + name);
assert(ex.memory instanceof WebAssembly.Memory);
ex._initialize();
ex.web_nor_erase();
ex.web_master(700);
ex.web_boot();
const initialDraws = ex.web_screen_draws();
for (let i=0; i<1024; i++) ex.web_render(128);
const draws = ex.web_screen_draws();
assert(draws > initialDraws, 'No new LCD draws');
const ptr = ex.web_screen();
assert(ptr >= 0 && ptr + 115200 <= ex.memory.buffer.byteLength);
const frame = Buffer.from(new Uint8Array(ex.memory.buffer, ptr, 115200));
assert(frame.some(b => b !== frame[0]), 'Uniform framebuffer');
await writeFile(output, frame);
console.log(JSON.stringify({wasmSha256:sha256(wasm),frameSha256:sha256(frame),width:240,height:240,bytes:frame.length,initialDraws,draws,sampleRate:ex.web_sample_rate(),state:'virtual-default-not-physical',audioOutput:false},null,2));

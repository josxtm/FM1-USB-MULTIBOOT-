// SPDX-License-Identifier: GPL-3.0-only
// Renderer shared by the audited BRIDGE-02 host and the Android replay.
// No clocks, signer, network, MIDI, audio sink or filesystem in this module.
(function () {
'use strict';
const frameBytes = 240 * 240 * 2;
const parameters = 114, globals = 27;

const bridgeExports = Object.freeze([
  'memory', '_initialize', 'bridge_init', 'bridge_identity', 'bridge_stage',
  'bridge_apply', 'bridge_read', 'web_screen', 'web_screen_draws', 'web_flash_writes_count',
]);

function view(ex, ptr, length) {
  const buffer = ex.memory.buffer;
  if (ptr <= 0 || ptr > buffer.byteLength - length) throw Error('Invalid WASM memory range');
  return new DataView(buffer, ptr, length);
}

function renderBridge(module, {track, dump}) {
  // One transaction per DUMP. Never carry unknown virtual state across snapshots.
  const ex = new WebAssembly.Instance(module).exports;
  ex._initialize();
  for (const t of track.tracks) {
    if (!ex.bridge_identity(t.engine, t.preset) || t.level < 0 || t.level > 127)
      throw Error('Unsupported TRACK identity or level');
  }
  ex.bridge_init();
  const before = ex.web_screen_draws();
  const values = [...dump.parameters, ...dump.globals];
  const stage = view(ex, ex.bridge_stage(), values.length * 2);
  values.forEach((value, i) => stage.setInt16(2 * i, value, true));
  const result = ex.bridge_apply(track.selected, dump.engine, dump.preset);
  if (result !== 0) throw Error('Rejected DUMP (bridge code ' + result + ')');

  const expected = [track.selected, dump.engine, dump.preset, ...values];
  const read = view(ex, ex.bridge_read(), expected.length * 2);
  const actual = expected.map((_, i) => read.getInt16(2 * i, true));
  if (actual.some((value, i) => value !== expected[i])) throw Error('Engine readback mismatch');
  const draws = ex.web_screen_draws();
  if (draws <= before || ex.web_flash_writes_count() !== 0) throw Error('Invalid redraw or NOR write');
  const fb = view(ex, ex.web_screen(), frameBytes);
  const frame = new Uint8Array(fb.buffer, fb.byteOffset, fb.byteLength).slice();
  return {
    selected: actual[0], engine: actual[1], preset: actual[2],
    parameters: actual.slice(3, 3 + parameters), globals: actual.slice(3 + parameters),
    drawsBefore: before, draws, frame,
  };
}

function renderOriginal(module) {
  const ex = new WebAssembly.Instance(module).exports;
  ex._initialize();
  ex.web_nor_erase(); // only volatile virtual NOR
  ex.web_master(700);
  ex.web_boot();
  const before = ex.web_screen_draws();
  // Advance exactly the audited virtual clock; discard all generated audio.
  for (let i = 0; i < 1024; i++) ex.web_render(128);
  const draws = ex.web_screen_draws();
  if (draws <= before) throw Error('No virtual redraw');
  const fb = view(ex, ex.web_screen(), frameBytes);
  return {draws, frame: new Uint8Array(fb.buffer, fb.byteOffset, fb.byteLength).slice()};
}

function compile(bytes, route) {
  const mod = new WebAssembly.Module(bytes);
  if (WebAssembly.Module.imports(mod).length) throw Error('Unexpected WASM imports');
  if (route === 'bridge') {
    const names = WebAssembly.Module.exports(mod).map(x => x.name);
    if (names.length !== bridgeExports.length || !bridgeExports.every(n => names.includes(n)))
      throw Error('Unexpected bridge ABI');
  } else if (route !== 'original') throw Error('Unknown WASM route');
  return mod;
}

const api = Object.freeze({bridgeExports, renderBridge, renderOriginal, compile});
if (typeof module !== 'undefined' && module.exports) module.exports = api;
else Object.defineProperty(globalThis, 'FeluccaVirtualKernel', {value: api});
})();

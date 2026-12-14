// SPDX-License-Identifier: GPL-3.0-only
// Build-time only: run the real audited reducer using its synthetic source.
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {FeluccaBridge} from './felucca-bridge.mjs';
import {info, track, dump, changed, syntheticSource} from './fixtures/felucca-184.mjs';

const [upstream, output] = process.argv.slice(2);
assert(upstream && output, 'Pass the pinned build tree and a staging directory');
const hash = data => createHash('sha256').update(data).digest('hex');
const original = readFileSync(join(upstream, 'build/emu/felucca.wasm'));
const variant = readFileSync(join(upstream, 'build/bridge/felucca-bridge.wasm'));
const originalHash = 'd4a73d499656b319d1cd88fd9b0fe2f5adc719cce3da59a6ad22e26f5d8b4f3b';
const variantHash = '3a84a55ddde663ef56f1c26567a166d55a891a70f9eab6a0461941788ad3ff26';
assert.equal(hash(original), originalHash);
assert.equal(hash(variant), variantHash);

const source = syntheticSource();
const host = new FeluccaBridge(variant, variantHash, source);
const before = dump();
host.accept(info);
host.accept(track());
const old = source.capture(host.beginDump(), 0, before);
host.accept(before, old);
host.accept(changed);
assert.equal(host.snapshot().parameterSnapshotKnown, false);
assert.throws(() => host.accept(before, old), /Unsolicited/);

host.accept(info);
host.accept(track());
const frame = dump({g: {0: 155}});
host.accept(frame, source.capture(host.beginDump(), 0, frame));
const s = host.snapshot();
assert(s.parameterSnapshotKnown && !s.liveSynchronized);
assert.equal(s.virtual.frameSha256, '05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0');
const receipt = JSON.stringify({
  track: {selected: s.virtual.selected, tracks: [
    {engine: 0, preset: 4, level: 104}, {engine: 12, preset: 4, level: 104},
    {engine: 3, preset: 0, level: 104}, {engine: 10, preset: 0, level: 104},
  ]},
  dump: {engine: s.virtual.engine, preset: s.virtual.preset,
    parameters: s.virtual.parameters, globals: s.virtual.globals},
});
mkdirSync(output, {recursive: true});
writeFileSync(join(output, 'felucca.wasm'), original);
writeFileSync(join(output, 'felucca-bridge.wasm'), variant);
writeFileSync(join(output, 'recipe.json'), receipt);
console.log('recipe.json SHA-256:', hash(receipt), 'bytes:', Buffer.byteLength(receipt));

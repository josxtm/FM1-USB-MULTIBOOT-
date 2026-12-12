// SPDX-License-Identifier: GPL-3.0-only
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {FeluccaState} from './felucca-state.mjs';
import {syntheticSource, info as fullInfo, twins, dump as fullDump, changed} from './fixtures/felucca-184.mjs';

const f = (cmd, ...p) => [240, 125, 70, 76, cmd, ...p, 247];
const info = f(1, 49, 46, 56, 46, 52, 0, 1, 1, 1, 16, 0, 65, 0, 1, 16);
const track = f(27, 0, 1, 0, 2, 0, 64, 0, 0);
const dump = f(4, 0, 2, 0, 64, 1, 64);
const source = syntheticSource();
function deliver(s, bytes = dump) {
  s.accept(bytes, source.capture(s.beginDump(), 0, bytes));
}

test('snapshot requires info track and dump', () => {
  const s = new FeluccaState(source);
  assert.throws(() => s.accept(dump));
  s.accept(info);
  s.accept(track);
  deliver(s);
  assert.equal(s.snapshot().parameterSnapshotKnown, true);
  assert.equal(s.snapshot().physicalScreenKnown, false);
  const copy = s.snapshot();
  copy.dump.parameters[0] = 99;
  assert.equal(s.snapshot().dump.parameters[0], 0);
});

test('push invalidates snapshot', () => {
  const s = new FeluccaState(source);
  s.accept(info);
  s.accept(track);
  deliver(s);
  s.accept(f(23, 0, 0, 1, 64));
  assert.equal(s.snapshot().parameterSnapshotKnown, false);
  deliver(s, dump.with(7, 1));
  s.accept(f(24, 0, 2, 0));
  assert.equal(s.snapshot().track, null);
  assert.throws(() => s.accept(dump));
});

test('mismatched preset and reset', () => {
  const s = new FeluccaState(source);
  s.accept(info);
  s.accept(track);
  deliver(s);
  assert.throws(() => deliver(s, f(4, 0, 3, 0, 64, 1, 64)), /Selected track changed/);
  assert.equal(s.snapshot().dump, null);
  s.reset();
  assert.equal(s.snapshot().info, null);
});

test('BRIDGE-02 / same epoch and revision cannot transfer evidence between hosts', () => {
  const a = new FeluccaState(source), b = new FeluccaState(source);
  for (const host of [a, b]) {
    host.accept(info);
    host.accept(track);
  }
  const proof = source.capture(a.beginDump(), 0, dump);
  b.beginDump();
  assert.throws(() => b.accept(dump, proof), /correlation/);
  assert.equal(b.snapshot().parameterSnapshotKnown, false);
  a.accept(dump, proof);
  assert.equal(a.snapshot().parameterSnapshotKnown, true);
  assert.throws(() => a.accept(dump, proof), /Unsolicited/);
  assert.equal(a.snapshot().dump, null);
});

test('BRIDGE-02 / last change per cell vetoes even a signed contradiction', () => {
  const s = new FeluccaState(source);
  s.accept(info);
  s.accept(track);
  s.accept(f(23, 0, 0, 2, 64));
  s.accept(f(23, 0, 0, 1, 64));
  s.accept(f(23, 1, 0, 3, 64));
  s.accept(track);
  assert.throws(() => deliver(s, dump.with(9, 3)), /contradicts/);
  assert.equal(s.snapshot().parameterSnapshotKnown, false);
});

// Mandatory even when the optional local WASM checkout is absent.
for (const [name, invalidation] of [['CHANGED', changed], ['TRACK with identical engine and preset', twins(1)]]) {
  test('AUDIT-02 / bare DUMP refused after ' + name, () => {
    const s = new FeluccaState(source);
    s.accept(fullInfo);
    s.accept(twins(0));
    const old = fullDump();
    deliver(s, old);
    assert.equal(s.snapshot().parameterSnapshotKnown, true);
    s.accept(invalidation);
    assert.equal(s.snapshot().dump, null);
    s.beginDump();
    assert.throws(() => s.accept(old), /Unverified/);
    assert.equal(s.snapshot().parameterSnapshotKnown, false);
    assert.equal(s.snapshot().dump, null);
  });
}

test('BRIDGE-02 / altered command cannot masquerade as an ignored reply', () => {
  const s = new FeluccaState(source);
  s.accept(info);
  s.accept(track);
  const proof = source.capture(s.beginDump(), 0, dump);
  assert.throws(() => s.accept(dump.with(4, 25), proof), /Expected DUMP/);
  assert.equal(s.snapshot().info, null);
});

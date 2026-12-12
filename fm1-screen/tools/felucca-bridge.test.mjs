// SPDX-License-Identifier: GPL-3.0-only
import {before, describe, test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {FeluccaBridge, bridgeExports} from './felucca-bridge.mjs';
import {FeluccaState} from './felucca-state.mjs';
import {
  frame, info, track, dump, twins, syntheticSource, analog, fm6, globals, changed, reload, stepChanged, trackChanged,
} from './fixtures/felucca-184.mjs';

const hash = data => createHash('sha256').update(data).digest('hex');
const root = process.env.FELUCCA;
const bpm155 = dump({g: {0: 155}});
const referenceHash = 'd4a73d499656b319d1cd88fd9b0fe2f5adc719cce3da59a6ad22e26f5d8b4f3b';
const bridgeHash = '3a84a55ddde663ef56f1c26567a166d55a891a70f9eab6a0461941788ad3ff26';

const source = syntheticSource();
function deliver(host, bytes, observedTrack) {
  const proof = source.capture(host.beginDump(), observedTrack, bytes);
  return host.accept(bytes, proof);
}

test('synthetic FL replies exercise the existing reducer, with opaque tail', () => {
  const state = new FeluccaState(source);
  state.accept(info);
  state.accept(track());
  deliver(state, dump(), 0);
  const s = state.snapshot();
  assert.deepEqual([...s.info.tail], [4, 16, 85, 1, 0]);
  assert.deepEqual(s.dump, {engine: 0, preset: 4, parameters: analog, globals});
  assert.equal(s.parameterSnapshotKnown, true);
});

describe('BRIDGE-01 + BRIDGE-02 / upstream v1.8.4', {
  skip: root ? false : 'Set FELUCCA to the upstream checkout with both WASM builds',
}, () => {
  let original, wasm, reference;
  const create = (options = source) => new FeluccaBridge(wasm, bridgeHash, options);
  function replay(bridge, d = dump(), t = track(), observedTrack = 0) {
    for (const f of [info, t]) assert.equal(bridge.accept(f), true);
    assert.equal(deliver(bridge, d, observedTrack), true);
    return bridge.snapshot();
  }
  function invalidated(bridge) {
    const s = bridge.snapshot();
    assert.equal(s.parameterSnapshotKnown, false);
    assert.equal(s.parameterSynchronized, false);
    assert.equal(s.parameterSnapshotRevision, null);
    assert.equal(s.virtualFrameRevision, null);
    assert.equal(s.virtual, null);
    assert.equal(s.liveSynchronized, false);
    assert.equal(s.dumpSourceSha256, null);
  }

  before(() => {
    original = readFileSync(join(root, 'build/emu/felucca.wasm'));
    wasm = readFileSync(join(root, 'build/bridge/felucca-bridge.wasm'));
    assert.equal(hash(original), referenceHash);
    assert.equal(hash(wasm), bridgeHash);
    const ex = new WebAssembly.Instance(new WebAssembly.Module(original)).exports;
    assert.equal(ex.bridge_apply, undefined);
    ex._initialize();
    ex.web_nor_erase();
    ex.web_master(700);
    ex.web_boot();
    for (let i = 0; i < 1024; i++) ex.web_render(128);
    reference = new Uint8Array(ex.memory.buffer, ex.web_screen(), 115200).slice();
    assert.equal(hash(reference), 'be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642');
  });

  test('AUDIT-01 raw RGB565 has high byte first and rejects the swapped control', () => {
    const raw = Buffer.from(reference);
    const swapped = Buffer.from(raw).swap16();
    let background = 0;
    for (let i = 0; i < raw.length; i += 2) {
      if (raw.readUInt16BE(i) === 0x2104) {
        background++;
        assert.equal(swapped.readUInt16BE(i), 0x0421);
      }
    }
    assert.equal(background, 36086);
    assert.notEqual(hash(swapped), hash(reference));
  });

  test('closed ABI, no imports, MIDI, audio buffers, panel or storage controls', () => {
    const module = new WebAssembly.Module(wasm);
    assert.deepEqual(WebAssembly.Module.imports(module), []);
    const names = WebAssembly.Module.exports(module).map(e => e.name);
    assert.deepEqual(names.sort(), [...bridgeExports].sort());
    assert(!names.some(n => /midi|out_|buttons|keys|enc|nor|test_|led/.test(n)));
    assert.throws(() => new FeluccaBridge(original, referenceHash), /ABI/);
    assert.throws(() => new FeluccaBridge(wasm, referenceHash), /SHA-256/);
  });

  test('unmodified default frame, full readback, provenance and detached copies', t => {
    const bridge = create();
    const s = replay(bridge);
    assert.equal(s.firmwareVersion, 'FELUCCA v1.8.4');
    assert.equal(s.sourceCommit, 'a099e112dafc1654127ad5c9e560257dd0d31159');
    assert.equal(s.rendererSha256, bridgeHash);
    assert.equal(s.parameterSynchronized, true);
    assert.equal(s.liveSynchronized, false);
    assert.equal(s.dumpSourceSha256, hash(source.sourceKey.export({format: 'der', type: 'spki'})));
    assert.equal(s.parameterSnapshotRevision, 3);
    assert.equal(s.virtualFrameRevision, 1);
    for (const key of ['physicalScreenKnown', 'physicalNavigationKnown', 'physicalCursorKnown',
      'physicalButtonsKnown', 'physicalLedsKnown', 'midiTx', 'audioOutput']) assert.equal(s[key], false);
    const v = s.virtual;
    assert.deepEqual(v.parameters, analog);
    assert.deepEqual(v.globals, globals);
    assert.deepEqual(v.frame, reference);
    assert.equal(v.frameSha256, hash(reference));
    assert(v.draws > v.drawsBefore);
    t.diagnostic(JSON.stringify({referenceHash, bridgeHash, frame: v.frameSha256,
      bytes: v.frame.length, before: v.drawsBefore, after: v.draws}));
    v.frame.fill(0);
    v.parameters[0] = 0;
    assert.deepEqual(bridge.snapshot().virtual.frame, reference);
    assert.deepEqual(bridge.snapshot().virtual.parameters, analog);
  });

  test('BPM changes pixels deterministically, ATAMT changes only memory on HOME', t => {
    const bridge = create();
    const a = replay(bridge, bpm155);
    assert.deepEqual(a, replay(create(), bpm155));
    const v = a.virtual;
    assert.equal(v.globals[0], 155);
    const differentBytes = v.frame.reduce((n, b, i) => n + (b !== reference[i]), 0);
    assert.equal(differentBytes, 268);
    assert.equal(v.frameSha256, '05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0');
    deliver(bridge, dump({p: {105: -48}}), 0);
    const hidden = bridge.snapshot().virtual;
    assert.equal(hidden.parameters[105], -48);
    assert.deepEqual(hidden.frame, reference);
    deliver(bridge, bpm155, 0);
    assert.deepEqual(bridge.snapshot().virtual, v);
    t.diagnostic(JSON.stringify({bpm155: v.frameSha256, differentBytes, atamtMinus48: hidden.frameSha256}));
  });

  test('selected track and engine transition use the actual FM6 descriptors', () => {
    const data = dump({engine: 12, params: fm6, p: {39: -64, 112: 31}});
    for (const [i, tr] of [[1, track(1)], [0, track(0, 12)]]) {
      const v = replay(create(), data, tr, i).virtual;
      assert.deepEqual([v.selected, v.engine, v.preset], [i, 12, 4]);
      assert.equal(v.parameters[39], -64);
      assert.equal(v.parameters[112], 31);
      assert.notDeepEqual(v.frame, reference);
    }
    assert.throws(() => replay(create(), dump({engine: 12, params: fm6, p: {113: 9}}), track(1), 1), /Rejected/);
  });

  test('CHANGED invalidates through fresh DUMP, remaining pushes require TRACK too', () => {
    const bridge = create();
    replay(bridge);
    bridge.accept(changed);
    invalidated(bridge);
    deliver(bridge, bpm155, 0);
    const s = bridge.snapshot();
    assert.equal(s.virtual.globals[0], 155);
    assert.equal(s.parameterSnapshotRevision, 5);
    assert.equal(s.virtualFrameRevision, 2);
    for (const f of [reload, stepChanged, trackChanged, track()]) {
      bridge.accept(f);
      invalidated(bridge);
      if (f[4] !== 27) {
        assert.throws(() => bridge.accept(dump()), /TRACK required/);
        bridge.accept(info);
        bridge.accept(track());
      }
      deliver(bridge, dump(), 0);
      assert.deepEqual(bridge.snapshot().virtual.frame, reference);
    }
  });

  test('INFO and disconnect remove the frame, epochs separate repeated revisions', () => {
    const bridge = create();
    const first = replay(bridge);
    assert.equal(bridge.accept(frame(25)), false);
    assert.deepEqual(bridge.snapshot(), first);
    bridge.accept(info);
    invalidated(bridge);
    bridge.reset();
    invalidated(bridge);
    assert.equal(bridge.snapshot().firmwareVersion, null);
    assert.throws(() => bridge.accept(dump()), /INFO/);
    const next = replay(bridge);
    assert(next.epoch > first.epoch);
    assert(next.virtualFrameRevision > first.virtualFrameRevision);
    assert.deepEqual(next.virtual, first.virtual);
  });

  test('malformed FL, incompatible profile, races, unsupported values fail closed', () => {
    const bridge = create();
    const counts = info.indexOf(0) + 1;
    for (const bad of [
      [], [256], frame(23, 0, 114, 0, 64), frame(24), frame(26, 64, 0), frame(32, 0, 4, 0, 64),
      info.with(counts - 2, 53), info.with(counts + 1, 113), info.with(counts + 4, 105),
      info.with(counts + 5, 66), track().with(6, 3), track().with(11, 2),
      dump().slice(0, -2).concat(247), dump({preset: 3}), dump({engine: 2}),
      dump({p: {105: -65}}), dump({g: {0: 241}}), dump({g: {19: 1}}), dump({g: {20: 2}}),
    ]) {
      replay(bridge);
      assert.throws(() => bad[4] === 4 ? deliver(bridge, bad, 0) : bridge.accept(bad));
      invalidated(bridge);
      assert.equal(bridge.snapshot().firmwareVersion, null);
    }
    for (const [e, p] of [[1, 0], [14, 0], [0, 12]]) {
      assert.throws(() => replay(bridge, dump({engine: e, preset: p}), track(0, e, p)), /identity/);
      invalidated(bridge);
    }
  });

  test('late invalid global leaves the entire WASM engine and frame untouched', () => {
    const ex = new WebAssembly.Instance(new WebAssembly.Module(wasm)).exports;
    ex._initialize();
    ex.bridge_init();
    const read = () => [...new Int16Array(ex.memory.buffer, ex.bridge_read(), 144)];
    const initial = read();
    const draws = ex.web_screen_draws();
    const stage = new Int16Array(ex.memory.buffer, ex.bridge_stage(), 141);
    stage.set([...fm6, ...globals]);
    stage[140] = 1; // G_DRREV is fixed
    assert.equal(ex.bridge_apply(1, 12, 4), 141);
    assert.equal(ex.bridge_apply(4, 0, 4), -1);
    assert.deepEqual(read(), initial);
    assert.deepEqual(new Uint8Array(ex.memory.buffer, ex.web_screen(), 115200), reference);
    assert.equal(ex.web_screen_draws(), draws);
    assert.equal(ex.web_flash_writes_count(), 0);
  });

  test('AUDIT-02 / CHANGED(155) never resurrects the previous DUMP(120)', () => {
    const bridge = create();
    const old = dump();
    for (const mode of ['bare', 'replay', 'in flight', 'new ticket', 'contradiction']) {
      bridge.accept(info);
      bridge.accept(track());
      const proof = source.capture(bridge.beginDump(), 0, old);
      bridge.accept(old, proof);
      assert.equal(bridge.snapshot().virtual.globals[0], 120);
      const late = mode === 'in flight' ? source.capture(bridge.beginDump(), 0, old) : proof;
      bridge.accept(changed);
      invalidated(bridge);
      if (mode === 'new ticket') bridge.beginDump();
      if (mode === 'contradiction') {
        assert.throws(() => deliver(bridge, old, 0), /contradicts CHANGED/);
      } else {
        assert.throws(() => bridge.accept(old, mode === 'bare' ? undefined : late),
          mode === 'new ticket' ? /correlation/ : /Unsolicited/);
      }
      invalidated(bridge);
      assert.equal(bridge.snapshot().firmwareVersion, null);
    }
    assert.equal(replay(bridge, bpm155).virtual.globals[0], 155);
  });

  test('AUDIT-02 / identical ANALOG PC4 tracks cannot exchange DUMPs', () => {
    const bridge = create();
    const old = dump({p: {105: -48}});
    for (const mode of ['bare', 'in flight', 'misattributed', 'relabelled']) {
      bridge.accept(info);
      bridge.accept(twins(0));
      const proof = source.capture(bridge.beginDump(), 0, old);
      if (mode === 'bare') {
        bridge.accept(old, proof);
        assert.equal(bridge.snapshot().virtual.selected, 0);
        assert.equal(bridge.snapshot().virtual.parameters[105], -48);
      }
      bridge.accept(twins(1));
      invalidated(bridge);
      if (mode === 'bare' || mode === 'in flight') {
        assert.throws(() => bridge.accept(old, mode === 'bare' ? undefined : proof), /Unsolicited/);
      } else {
        const ticket = bridge.beginDump();
        assert.deepEqual([ticket.selected, ticket.engine, ticket.preset], [1, 0, 4]);
        const wrong = mode === 'misattributed' ? source.capture(ticket, 0, old)
          : {...proof, observedTrack: 1};
        assert.throws(() => bridge.accept(old, wrong), /origin or correlation/);
      }
      invalidated(bridge);
    }
    const s = replay(bridge, dump(), twins(1), 1);
    assert.deepEqual([s.virtual.selected, s.virtual.parameters[105]], [1, 0]);
    assert.equal(s.virtualFrameRevision, 2);
  });

  test('BRIDGE-02 / raw FL, missing source, wrong key and modified bytes fail closed', () => {
    const untrusted = create({});
    untrusted.accept(info);
    untrusted.accept(track());
    assert.throws(() => untrusted.beginDump(), /No trusted/);
    invalidated(untrusted);
    const bridge = create();
    const other = syntheticSource();
    for (const mode of ['unsolicited', 'missing', 'wrong source', 'modified']) {
      replay(bridge);
      if (mode === 'unsolicited') {
        assert.throws(() => bridge.accept(dump()), /Unsolicited/);
      } else {
        const ticket = bridge.beginDump();
        invalidated(bridge);
        const signer = mode === 'wrong source' ? other : source;
        const proof = mode === 'missing' ? undefined : signer.capture(ticket, 0, dump());
        assert.throws(() => bridge.accept(mode === 'modified' ? bpm155 : dump(), proof), /Unverified/);
      }
      invalidated(bridge);
    }
  });

  test('BRIDGE-02 / one pending capture, monotonic expiry, reset and ABA changes', () => {
    let now = 100;
    const bridge = create({sourceKey: source.sourceKey, now: () => now});
    for (const age of [1000, -1, NaN]) {
      now = 100;
      bridge.accept(info);
      bridge.accept(track());
      const proof = source.capture(bridge.beginDump(), 0, dump());
      now += age;
      assert.throws(() => bridge.accept(dump(), proof), /Stale/);
      invalidated(bridge);
    }
    now = 2000;
    replay(bridge);
    bridge.beginDump();
    assert.throws(() => bridge.beginDump(), /Overlapping/);
    invalidated(bridge);
    for (const f of [null, info, twins(1), reload, stepChanged, trackChanged]) {
      bridge.accept(info);
      bridge.accept(twins(0));
      const proof = source.capture(bridge.beginDump(), 0, dump());
      if (f) bridge.accept(f);
      else {
        bridge.reset();
        bridge.accept(info);
      }
      bridge.accept(twins(0));
      bridge.beginDump();
      assert.throws(() => bridge.accept(dump(), proof), /correlation/);
      invalidated(bridge);
    }
  });

  test('AUDIT-02 / 282 v14 extremes leave the engine, frame, draws and NOR intact', t => {
    const ex = new WebAssembly.Instance(new WebAssembly.Module(wasm)).exports;
    ex._initialize();
    ex.bridge_init();
    const read = () => [...new Int16Array(ex.memory.buffer, ex.bridge_read(), 144)];
    const baseline = read();
    assert.deepEqual(baseline, [0, 0, 4, ...analog, ...globals]);
    const frame = () => new Uint8Array(ex.memory.buffer, ex.web_screen(), 115200);
    const draws = ex.web_screen_draws();
    const stage = new Int16Array(ex.memory.buffer, ex.bridge_stage(), 141);
    let rejects = 0;
    for (let i = 0; i < stage.length; i++) {
      for (const value of [-8192, 8191]) {
        stage.set(baseline.slice(3));
        stage[i] = value;
        assert.equal(ex.bridge_apply(0, 0, 4), i + 1);
        assert.deepEqual(read(), baseline);
        assert.deepEqual(frame(), reference);
        assert.equal(ex.web_flash_writes_count(), 0);
        assert.equal(ex.web_screen_draws(), draws);
        rejects++;
      }
    }
    assert.equal(rejects, 282);
    stage.set(baseline.slice(3));
    stage[114] = 155;
    assert.equal(ex.bridge_apply(0, 0, 4), 0);
    assert.deepEqual(read(), baseline.with(117, 155));
    assert.equal(hash(frame()), '05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0');
    assert(ex.web_screen_draws() > draws);
    assert.equal(ex.web_flash_writes_count(), 0);
    t.diagnostic(JSON.stringify({rejects, validAfterFailures: true, virtualFlashWrites: 0}));
  });
});

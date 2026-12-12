// SPDX-License-Identifier: GPL-3.0-only
import {generateKeyPairSync, sign} from 'node:crypto';
import {dumpMessage} from '../felucca-state.mjs';

// Synthetic receive-only fixtures. Values read from the v1.8.4 host boot,
// with explicit variations in the tests. No instrument capture.
export const frame = (command, ...payload) => [240, 125, 70, 76, command, ...payload, 247];
const ascii = s => [...Buffer.from(s, 'ascii'), 0];
const v14 = value => [(value + 8192) & 127, (value + 8192) >> 7];
const names = ['ANALOG', '-', 'PHASE', 'LOFI', 'SAMPLE', 'VOICE', 'TRIO',
  'WHEEL', 'GRAIN', 'PHYS', 'DRUM', 'NOISE', 'FM6', 'SLICE'];
export const info = frame(1, ...ascii('FELUCCA v1.8.4'), 14, 114, 27, 64, 106,
  ...names.flatMap(ascii), 4, 16, 0x55, 1, 0); // abbreviated, opaque tail
export function track(selected = 0, engine = 0, preset = 4) {
  return frame(27, selected, 4, ...[[engine, preset], [12, 4], [3, 0], [10, 0]]
    .flatMap(pair => [...pair, ...v14(104), 0, 0]));
}

export const analog = [
  104, 0, 55, 20, 30, 48, 0, 0, 0, 60, 0, 0, 0, 0, 0, 0,
  0, 0, 2, 1, 64, 0, 127, 0, 0, 0, 0, 0, 0, 16, 2, 0,
  64, 20, 0, 45, 15, 2, 0, 0, 0, 0, 0, 0, 40, 0, 1, 1,
  127, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 127,
  0, 127, 0, 0, 127, 0, 127, 0, 0, 127, 0, 127, 0, 0, 127, 0,
  127, 0, 0, 127, 127, 127, 127, 127, 127, 127, 127, 0, 0, 0, 1, 0,
  0, 64, 96, 96, 127, 0, 0, 0, 0, 0, 0, 0, 0, 0, 50, 100,
  25, 64,
];
export const fm6 = [
  104, 0, 0, 127, 0, 0, 0, 0, 0, 60, 0, 0, 0, 0, 0, 0,
  0, 0, 2, 1, 64, 0, 127, 0, 0, 0, 0, 0, 0, 16, 2, 0,
  64, 0, 60, 30, 70, 0, 0, 0, 0, 0, 0, 0, 40, 0, 1, 1,
  127, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 127,
  0, 127, 0, 0, 127, 0, 127, 0, 0, 127, 0, 127, 0, 0, 127, 0,
  127, 0, 0, 127, 127, 127, 127, 127, 127, 127, 127, 0, 0, 0, 1, 0,
  0, 64, 96, 96, 127, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  30, 4,
];
export const globals = [
  120, 0, 0, 0, 1, 60, 70, 90, 90, 60, 40, 60, 0, 0, 0, 0,
  1, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0,
];

export function dump({engine = 0, preset = 4, params = analog, p = {}, g = {}} = {}) {
  const values = [...Object.assign([...params], p), ...Object.assign([...globals], g)];
  return frame(4, engine, preset, ...values.flatMap(v14));
}
export const changed = frame(23, 1, 0, ...v14(155));
export const reload = frame(24, 0, 4, 0);
export const stepChanged = frame(26, 63, 0);
export const trackChanged = frame(32, 1, 39, ...v14(-24));

// Test-only source. Keep signing keys out of the host and never sign arbitrary
// live traffic. These fixtures know the originating track when they are made.
export function syntheticSource() {
  const {publicKey, privateKey} = generateKeyPairSync('ed25519');
  return {
    sourceKey: publicKey,
    capture(ticket, observedTrack, bytes) {
      const signature = sign(null, dumpMessage(ticket, observedTrack, bytes), privateKey);
      return {observedTrack, signature};
    },
  };
}

export const twins = selected => track(selected).with(13, 0); // both ANALOG / PC4

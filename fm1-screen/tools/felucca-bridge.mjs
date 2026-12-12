// SPDX-License-Identifier: GPL-3.0-only
// BRIDGE-02. Offline host adapter for the pinned web engine. No transport.
import {createHash} from 'node:crypto';
import {decodeFL} from './felucca-fl.mjs';
import {FeluccaState} from './felucca-state.mjs';

import kernel from '../assets/felucca-lab/kernel.js';
export const bridgeExports = kernel.bridgeExports;

const sourceCommit = 'a099e112dafc1654127ad5c9e560257dd0d31159';
const engines = ['ANALOG', '-', 'PHASE', 'LOFI', 'SAMPLE', 'VOICE', 'TRIO',
  'WHEEL', 'GRAIN', 'PHYS', 'DRUM', 'NOISE', 'FM6', 'SLICE'];
const parameters = 114, globals = 27, tracks = 4, steps = 64;
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

function validateProfile(info) {
  if (info.version !== 'FELUCCA v1.8.4' || info.parameterCount !== parameters ||
      info.globalCount !== globals || info.engineParameterStart !== 106 ||
      info.stepCount !== steps || info.engineCount !== engines.length ||
      engines.some((name, i) => info.engineNames[i] !== name)) {
    throw Error('Unsupported FL INFO profile');
  }
  // The capability tail stays opaque.
}

function validatePush(command, p) {
  // Pushes are invalidations only. Never apply their values or infer a page.
  switch (command) {
    case 23:
      if (p.length !== 4 || p[0] > 1 || p[1] >= (p[0] ? globals : parameters))
        throw Error('Invalid CHANGED');
      break;
    case 24:
      if (p.length !== 3 || p[0] >= engines.length || p[0] === 1 || p[2] >= tracks)
        throw Error('Invalid RELOAD');
      break;
    case 26:
      if (p.length !== 2 || p[0] >= steps || p[1] >= tracks)
        throw Error('Invalid STEP_CHANGED');
      break;
    case 32:
      if (p.length !== 4 || p[0] >= tracks || ![0, 39, 40].includes(p[1]))
        throw Error('Invalid TRACK_CHANGED');
  }
}

export class FeluccaBridge {
  #module;
  #hash;
  #state;
  #frameRevision = 0;
  #current = null;

  constructor(wasm, trustedSha256, options) {
    this.#state = new FeluccaState(options);
    const bytes = Uint8Array.from(wasm);
    this.#hash = sha256(bytes);
    if (this.#hash !== trustedSha256) throw Error('Unexpected bridge SHA-256');
    this.#module = kernel.compile(bytes, 'bridge');
  }

  reset() {
    this.#state.reset();
    this.#current = null;
  }

  beginDump() {
    this.#current = null;
    return this.#state.beginDump();
  }

  accept(input, proof) {
    try {
      // Work on one bounded copy, without truncating invalid bytes to uint8.
      if (!(Array.isArray(input) || input instanceof Uint8Array) || input.length > 664)
        throw Error('Invalid FL input');
      const frame = Array.from(input);
      const {command, payload} = decodeFL(frame);
      validatePush(command, payload);
      if (!this.#state.accept(frame, proof)) return false;
      this.#current = null;
      const snapshot = this.#state.snapshot();
      if (command === 1) validateProfile(snapshot.info);
      if (command === 27 && (!snapshot.info || snapshot.track.tracks.length !== tracks))
        throw Error('Expected INFO and four tracks');
      if (snapshot.parameterSnapshotKnown) {
        const frame = kernel.renderBridge(this.#module, snapshot);
        this.#current = {...frame, frameSha256: sha256(frame.frame)};
        this.#frameRevision++;
      }
      return true;
    } catch (error) {
      // Even a malformed notification can mean that our old frame is stale.
      this.reset();
      throw error;
    }
  }

  snapshot() {
    return {
      sourceCommit, firmwareVersion: this.#state.version, rendererSha256: this.#hash,
      dumpSourceSha256: this.#state.dumpSourceSha256, liveSynchronized: false,
      epoch: this.#state.epoch, stateRevision: this.#state.revision,
      parameterSnapshotRevision: this.#current ? this.#state.revision : null,
      virtualFrameRevision: this.#current ? this.#frameRevision : null,
      parameterSnapshotKnown: !!this.#current, parameterSynchronized: !!this.#current,
      physicalScreenKnown: false, physicalNavigationKnown: false, physicalCursorKnown: false,
      physicalButtonsKnown: false, physicalLedsKnown: false, midiTx: false, audioOutput: false,
      virtual: structuredClone(this.#current),
    };
  }
}

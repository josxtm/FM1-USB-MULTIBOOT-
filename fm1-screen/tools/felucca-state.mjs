// SPDX-License-Identifier: GPL-3.0-only
import {createHash, KeyObject, randomUUID, verify} from 'node:crypto';
import {performance} from 'node:perf_hooks';
import {decodeFL, decodeInfo, decodeTrack, decodeDump, decodeChanged} from './felucca-fl.mjs';

const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const windowMs = 1000;

// Out-of-band producer contract. The observed track comes from the source at
// capture, never from the selected track at delivery. FL alone cannot sign this.
export function dumpMessage(ticket, observedTrack, frame) {
  const {nonce, epoch, revision, selected, engine, preset} = ticket;
  return Buffer.from(JSON.stringify(['FM1/FL/DUMP/1', nonce, epoch, revision,
    selected, engine, preset, observedTrack, sha256(Uint8Array.from(frame))]));
}

export class FeluccaState {
  #key;
  #source;
  #now;
  #epoch = 0;
  #revision = 0;
  #info = null;
  #track = null;
  #dump = null;
  #pending = null;
  #changes = new Map();

  constructor({sourceKey, now = () => performance.now()} = {}) {
    if (sourceKey !== undefined) {
      if (!(sourceKey instanceof KeyObject) || sourceKey.type !== 'public' ||
          sourceKey.asymmetricKeyType !== 'ed25519') throw Error('Expected Ed25519 public key');
      this.#key = sourceKey;
      this.#source = sha256(sourceKey.export({format: 'der', type: 'spki'}));
    }
    this.#now = now;
  }

  get epoch() { return this.#epoch; }
  get revision() { return this.#revision; }
  get version() { return this.#info?.version ?? null; }
  get dumpSourceSha256() { return this.#dump ? this.#source : null; }

  reset() {
    this.#epoch++;
    this.#revision = 0;
    this.#info = this.#track = this.#dump = this.#pending = null;
    this.#changes.clear();
  }

  // Local challenge only. No FL request is sent. Never retag an incoming DUMP.
  beginDump() {
    try {
      if (!this.#info || !this.#track) throw Error('INFO and TRACK required');
      if (!this.#key) throw Error('No trusted DUMP source');
      if (this.#pending) throw Error('Overlapping DUMP');
      const started = this.#now();
      if (!Number.isFinite(started)) throw Error('Invalid clock');
      const {selected, tracks} = this.#track;
      const {engine, preset} = tracks[selected];
      const ticket = Object.freeze({nonce: randomUUID(), epoch: this.#epoch,
        revision: this.#revision, selected, engine, preset});
      this.#dump = null;
      this.#pending = {started, ticket};
      return ticket;
    } catch (error) {
      this.reset();
      throw error;
    }
  }

  #receiveDump(frame, proof) {
    if (!this.#info || !this.#track) throw Error('INFO and TRACK required');
    const pending = this.#pending;
    this.#pending = null;
    if (!pending) throw Error('Unsolicited DUMP');
    const {started, ticket} = pending;
    const {observedTrack, signature} = proof ?? {};
    if (observedTrack !== ticket.selected || !(signature instanceof Uint8Array) ||
        signature.length !== 64 || !verify(null, dumpMessage(ticket, observedTrack, frame),
          this.#key, signature)) throw Error('Unverified DUMP origin or correlation');
    const age = this.#now() - started;
    if (!Number.isFinite(age) || age < 0 || age >= windowMs ||
        this.#epoch !== ticket.epoch || this.#revision !== ticket.revision)
      throw Error('Stale DUMP');

    const dump = decodeDump(frame, this.#info.parameterCount, this.#info.globalCount);
    if (dump.engine !== ticket.engine || dump.preset !== ticket.preset)
      throw Error('Selected track changed');
    // A conflicting base value is ambiguous even with a valid signature.
    // CHANGED is a veto, never a write to the renderer.
    for (const [key, {scope, id, value, track}] of this.#changes) {
      if (!scope && track !== ticket.selected) continue;
      if ((scope ? dump.globals : dump.parameters)[id] !== value)
        throw Error('DUMP contradicts CHANGED');
      this.#changes.delete(key);
    }
    this.#dump = dump;
  }

  accept(input, proof) {
    try {
      const frame = Array.from(input);
      const {command} = decodeFL(frame);
      if (proof !== undefined && command !== 4) throw Error('Expected DUMP command');
      switch (command) {
        case 1:
          this.reset();
          this.#info = decodeInfo(frame);
          break;
        case 27:
          this.#track = decodeTrack(frame);
          break;
        case 4:
          this.#receiveDump(frame, proof);
          break;
        case 23: {
          const change = decodeChanged(frame);
          const {scope, id} = change;
          const track = scope ? 'global' : this.#track?.selected;
          if (!this.#info || track === undefined || scope > 1 ||
              id >= (scope ? this.#info.globalCount : this.#info.parameterCount))
            throw Error('Invalid CHANGED context');
          this.#changes.set(track + '/' + id, {...change, track});
          break;
        }
        case 24: case 26: case 32:
          this.#track = null;
          break;
        default: return false;
      }
      if (command !== 4) this.#pending = this.#dump = null;
      this.#revision++;
      return true;
    } catch (error) {
      this.reset();
      throw error;
    }
  }

  snapshot() {
    return structuredClone({info: this.#info, track: this.#track, dump: this.#dump,
      epoch: this.#epoch, revision: this.#revision, dumpSourceSha256: this.dumpSourceSha256,
      parameterSnapshotKnown: !!this.#dump, physicalScreenKnown: false});
  }
}

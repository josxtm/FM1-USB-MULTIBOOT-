// SPDX-License-Identifier: GPL-3.0-only
// Consume offline evidence exported by a capture producer; never open a transport.
import {decodeFL, decodeInfo, decodeTrack, decodeDump, decodeChanged, v14} from './felucca-fl.mjs';

const MAX_RECORDS = 10000, MAX_FRAME = 664;
const engines = ['ANALOG', '-', 'PHASE', 'LOFI', 'SAMPLE', 'VOICE', 'TRIO',
  'WHEEL', 'GRAIN', 'PHYS', 'DRUM', 'NOISE', 'FM6', 'SLICE'];
const engineOK = n => Number.isInteger(n) && n >= 0 && n < engines.length && n !== 1;
const require = (condition, message) => { if (!condition) throw Error(message); };

export function inspectCapture(capture) {
  require(capture?.schema === 1 && Array.isArray(capture.records) &&
    capture.records.length <= MAX_RECORDS, 'Unsupported capture envelope');
  let profile = null, previousSeq = null, previousUs = null, epoch = 0;
  const counts = {rx:0, observedTx:0, gaps:0, boundaries:0, malformed:0, other:0};
  const observations = [];
  const invalidate = (seq, reason) => {
    epoch++; profile = null;
    observations.push({seq, epoch, kind:'boundary', reason});
  };
  for (const r of capture.records) {
    require(Number.isSafeInteger(r?.seq) && r.seq >= 0 &&
      Number.isSafeInteger(r.monotonicUs) && r.monotonicUs >= 0, 'Invalid record identity');
    require(previousSeq === null || r.seq > previousSeq, 'Duplicate or reordered record');
    require(previousUs === null || r.monotonicUs >= previousUs, 'Nonmonotonic capture clock');
    if (previousSeq !== null && r.seq !== previousSeq + 1) {
      counts.gaps++; invalidate(r.seq, 'sequence-gap');
    }
    previousSeq = r.seq; previousUs = r.monotonicUs;
    if (['gap','disconnect','reconnect','overflow'].includes(r.kind)) {
      counts.boundaries++; invalidate(r.seq, r.kind); continue;
    }
    require(r.kind === 'frame' && ['rx','tx'].includes(r.direction), 'Invalid record kind/direction');
    if (r.direction === 'tx') {
      // The external recorder may have observed traffic. Never replay it.
      counts.observedTx++; invalidate(r.seq, 'external-tx-observed'); continue;
    }
    counts.rx++;
    try {
      require(Array.isArray(r.bytes) && r.bytes.length <= MAX_FRAME, 'Invalid frame size');
      const {command, payload:p} = decodeFL(r.bytes);
      const entry = {seq:r.seq, epoch, command};
      if (command === 1) {
        const info = decodeInfo(r.bytes);
        require(info.version === 'FELUCCA v1.8.4' && info.engineCount === engines.length &&
          info.parameterCount === 114 && info.globalCount === 27 && info.stepCount === 64 &&
          info.engineParameterStart === 106 && info.tail[0] === 4 &&
          engines.every((e,i) => info.engineNames[i] === e), 'Unsupported INFO profile');
        profile = info;
        observations.push({...entry, kind:'info', version:info.version});
      } else if (command === 27) {
        require(profile, 'INFO required');
        const track = decodeTrack(r.bytes);
        require(track.tracks.length === 4 && track.tracks.every(t => engineOK(t.engine)), 'Invalid TRACK profile');
        observations.push({...entry, kind:'track-selection-observed', selected:track.selected, tracks:track.tracks});
      } else if (command === 4) {
        require(profile, 'INFO required');
        const dump = decodeDump(r.bytes,114,27);
        require(engineOK(dump.engine), 'Invalid DUMP engine');
        observations.push({...entry, kind:'ambiguous-dump', track:null, engine:dump.engine,
          preset:dump.preset, parameterCount:dump.parameters.length, globalCount:dump.globals.length});
      } else if (command === 29) {
        require(profile && p.length === 3+2*114 && p[0] < 4 && engineOK(p[1]), 'Invalid TRACK_DUMP');
        // Explicit track identity is a wire field, not evidence of origin/freshness.
        const parameters = Array.from({length:114},(_,i)=>v14(p[3+2*i],p[4+2*i]));
        observations.push({...entry, kind:'track-dump-observed', track:p[0], engine:p[1],
          preset:p[2], parameters, globals:null});
      } else if ([23,24,26,32].includes(command)) {
        if (command === 23) {
          const change = decodeChanged(r.bytes);
          require(change.scope < 2 && change.id < (change.scope ? 27 : 114), 'Invalid CHANGED');
        } else if (command === 24) require(p.length===3 && engineOK(p[0]) && p[2]<4,'Invalid RELOAD');
        else if (command === 26) require(p.length===2 && p[0]<64 && p[1]<4,'Invalid STEP_CHANGED');
        else require(p.length===4 && p[0]<4 && [0,39,40].includes(p[1]),'Invalid TRACK_CHANGED');
        // The push is an observation, not a reconstruction of current state.
        epoch++;
        observations.push({...entry, epoch, kind:'push-observed'});
      } else {
        counts.other++; invalidate(r.seq, 'unhandled-command');
      }
    } catch (error) {
      counts.malformed++; invalidate(r.seq, 'malformed-or-unsupported-frame');
    }
  }
  return {schema:1, provenance:'offline-unverified-capture', captureOriginVerified:false,
    liveSynchronized:false, physicalScreenKnown:false, parameterSnapshotKnown:false,
    rendererInvoked:false, transportOpened:false, epoch, counts, observations};
}

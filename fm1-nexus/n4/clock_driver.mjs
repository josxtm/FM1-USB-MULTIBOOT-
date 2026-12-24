// Reads only synthetic scalar timing probes from stdin; no tracks, media or devices.
import { readFileSync } from 'node:fs';
import { parse } from './json.mjs';
import { projectRow } from './clock.mjs';
const cases = JSON.parse(readFileSync(0,'utf8'));
const result = cases.map(c => {
  try {
    const row = parse(new TextEncoder().encode(c.row));
    return {ordinal:c.ordinal,projection:projectRow(row,
      {frames:c.frames,rate:c.rate,anchor:null}, {}, [])};
  } catch {
    return {ordinal:c.ordinal,projection:{status:"CONSUMER_REJECTED"}};
  }
});
process.stdout.write(JSON.stringify(result));

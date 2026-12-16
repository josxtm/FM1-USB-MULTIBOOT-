// Public R01. The trusted adapter owns authentication, conditional writes and reconciliation.
const MAX_BYTES = 4 * 1024 * 1024;
const gitId = value => typeof value === 'string' && /^[a-f0-9]{40}$/.test(value);
const stable = x => JSON.stringify(Object.fromEntries(Object.keys(x).sort().map(k => [k,x[k]])));

// Accept only the compact, LF-terminated JSONL emitted by this writer. Never
// normalize the committed prefix (including duplicate keys) on the next append.
export function decodeLedger(content) {
  if (typeof content !== 'string' || Buffer.byteLength(content) > MAX_BYTES)
    throw Error('invalid ledger size');
  if (content === '') return [];
  if (!content.endsWith('\n')) throw Error('incomplete ledger');
  const events = [];
  let start = 0;
  while (start < content.length) {
    const end = content.indexOf('\n',start);
    const line = content.slice(start,end);
    if (!line || events.length >= 10000) throw Error('invalid ledger framing');
    const event = JSON.parse(line);
    if (JSON.stringify(event) !== line) throw Error('noncanonical ledger record');
    events.push(event);
    start = end + 1;
  }
  return events;
}

export async function appendCAS(io,replay,event,max=3) {
  if (!Number.isInteger(max) || max < 1 || max > 5) throw Error('bad retry bound');
  let prefix = '';
  for (let n=0; n<max; n++) {
    const current = await io.read();
    if (!gitId(current.blob)) throw Error('invalid ledger read');
    const events = decodeLedger(current.content);
    if (!current.content.startsWith(prefix)) throw Error('ledger prefix changed');
    replay(events);
    // Deduplication is information only. It never grants permission to run.
    if (events.some(x => stable(x) === stable(event)))
      return {status:'ALREADY_RECORDED',blob:current.blob};
    replay([...events,event]);
    prefix = current.content;
    const next = prefix + JSON.stringify(event) + '\n';
    if (Buffer.byteLength(next) > MAX_BYTES || events.length >= 10000)
      throw Error('ledger capacity exceeded');
    const result = await io.compareAndSwap(current.blob,next);
    if (result?.status === 'committed' && gitId(result.commit))
      return {status:'COMMITTED',commit:result.commit};
    if (result?.status !== 'conflict') throw Error('unknown write outcome; reconcile before retry');
  }
  return {status:'CONFLICT_LIMIT'};
}

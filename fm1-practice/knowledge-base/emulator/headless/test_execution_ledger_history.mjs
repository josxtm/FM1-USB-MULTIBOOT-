// Public synthetic R01 control-plane projections only. No provider calls.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { replay } from './execution_ledger.mjs';

const h = digit => digit.repeat(64);
const id = h('a'), revision = '1'.repeat(40);
const submit = {type:'submit', id, consumer:'screen', request:h('1'), revision,
  classification:'PUBLIC_SYNTHETIC_TEST'};
const claim = (attempt, key) => ({type:'claim', id, attempt, claim:h(key)});
function failed(attempt, key, conclusion) {
  const run = {id, attempt, run:100+attempt, run_attempt:1};
  return [claim(attempt,key), {type:'bind', ...run, claim:h(key), revision},
    {type:'terminal_failure', ...run, conclusion}];
}
const retry = attempt => ({type:'retry', id, attempt, approval:h(String(attempt))});
const second = [submit, ...failed(1,'b','cancelled'), retry(1)];
const third = [...second, ...failed(2,'c','timed_out'), retry(2)];

test('reject reuse by a later attempt of the same job', () => {
  assert.throws(() => replay([...second,claim(2,'b')]), /claim denied/);
});
test('reject reuse by another job while the first is pending again', () => {
  const other = h('f');
  assert.throws(() => replay([...second, {...submit,id:other,consumer:'fwi-001'},
    {...claim(1,'b'),id:other}]), /claim denied/);
});
test('both prior claims remain spent after two retries', () => {
  for (const old of ['b','c']) assert.throws(() => replay([...third,claim(3,old)]), /claim denied/);
});
test('new claim succeeds, old run remains spent and the third failure is final', () => {
  const events = [...third,...failed(3,'d','failure')];
  assert.equal(replay(events)[id].state,'failed');
  assert.throws(() => replay([...events,retry(3)]), /retry denied/);
  assert.throws(() => replay([...third,claim(3,'d'),{...events.at(-2),run:101}]), /run binding denied/);
});
test('an unbound claim cannot be retried, replay is independent and repeatable', () => {
  const events = [...second,claim(2,'d')];
  const before = JSON.stringify(events);
  assert.throws(() => replay([...events,retry(2)]), /retry denied/);
  assert.deepEqual(replay(events),replay(events));
  assert.equal(JSON.stringify(events),before);
  assert.equal(replay([submit,claim(1,'d')])[id].state,'claimed');
});

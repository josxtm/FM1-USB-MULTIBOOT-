// SPDX-License-Identifier: GPL-3.0-only
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {mkdtempSync, readFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import test, {after} from 'node:test';
import {createContext, runInContext} from 'node:vm';
import assert from 'node:assert/strict';

let staged = process.env.FELUCCA_ANDROID_ASSETS;
if (!staged && process.env.FELUCCA) {
  staged = mkdtempSync(join(tmpdir(), 'felucca-android-ci-'));
  after(() => rmSync(staged, {recursive: true, force: true}));
  const stage = fileURLToPath(new URL('./felucca-stage-android.mjs', import.meta.url));
  execFileSync(process.execPath, [stage, process.env.FELUCCA, staged]);
}
const assets = new URL('../assets/felucca-lab/', import.meta.url);
const script = ['kernel.js', 'replay.js'].map(name => readFileSync(new URL(name, assets), 'utf8')).join('\n');
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
for (const [route, name, expected, draws] of [
  ['original', 'felucca.wasm', 'be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642', 105],
  ['bridge', 'felucca-bridge.wasm', '05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0', null],
]) {
  test('Android bounded virtual replay: ' + route, {skip: !staged && 'Assets not staged'}, () => {
    const data = readFileSync(join(staged, name)).toString('base64');
    const receipt = route === 'original' ? null : JSON.parse(readFileSync(join(staged, 'recipe.json')));
    const context = createContext({atob, btoa});
    runInContext(script, context);
    const replay = context.FeluccaReplay;
    for (let i = 0; i < data.length; i += 32768) assert.equal(replay.append(data.slice(i, i + 32768)), true);
    const result = replay.render(route, receipt);
    assert.equal(result.source, 'virtual-offline');
    assert.equal(result.live, false);
    assert(result.draws > 0);
    if (draws) assert.equal(result.draws, draws);
    const frame = Buffer.from(result.frame, 'base64');
    assert.equal(frame.length, 115200);
    assert.equal(digest(frame), expected);
    assert.equal(replay.render(route, receipt), null);
  });
}

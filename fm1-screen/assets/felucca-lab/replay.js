// SPDX-License-Identifier: GPL-3.0-only
// Private WebView protocol: no user inputs. Native code supplies only checked APK assets.
(function () {
'use strict';
let parts = [];
let length = 0;
const maxBase64 = 1080000;
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
function append(part) {
  if (length + part.length > maxBase64 || parts.length >= 40) throw Error('WASM input too large');
  length += part.length;
  parts.push(part);
  return true;
}
function render(route, receipt) {
  const binary = bytes(parts.join(''));
  parts = [];
  length = 0;
  try {
    const kernel = globalThis.FeluccaVirtualKernel;
    const mod = kernel.compile(binary, route);
    const outcome = route === 'original' ? kernel.renderOriginal(mod) : kernel.renderBridge(mod, receipt);
    let frame = '';
    for (let i = 0; i < outcome.frame.length; i += 8192) {
      frame += String.fromCharCode(...outcome.frame.subarray(i, i + 8192));
    }
    return {frame: btoa(frame), draws: outcome.draws, source: 'virtual-offline', live: false};
  } catch {
    return null;
  }
}
Object.defineProperty(globalThis, 'FeluccaReplay', {value: Object.freeze({append, render})});
})();

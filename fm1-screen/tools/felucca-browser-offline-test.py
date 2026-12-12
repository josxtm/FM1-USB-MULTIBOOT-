#!/usr/bin/env python3
"""Chromium/V8 desktop parity check, not an Android WebView device test."""
import base64
import hashlib
import json
from pathlib import Path
import statistics
import sys
import time

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
staged, chromium = Path(sys.argv[1]), sys.argv[2]
assets = root / "assets/felucca-lab"
csp = ("default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval'; "
       "connect-src 'none'; base-uri 'none'; form-action 'none'")
page_source = (f'<!doctype html><meta charset=utf-8><meta http-equiv="Content-Security-Policy" '
               f'content="{csp}"><script>' + (assets / "kernel.js").read_text() + "\n"
               + (assets / "replay.js").read_text() + "</script>")
page_url = "data:text/html;base64," + base64.b64encode(page_source.encode()).decode()
sha = lambda b: hashlib.sha256(b).hexdigest()
original = "be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642"
bridge = "05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0"
stats, requests, errors = [], [], []
with sync_playwright() as pw:
    with pw.chromium.launch(executable_path=chromium, headless=True) as browser:
        context = browser.new_context(offline=True)
        for route, file, receipt, expected in (
                ("original", "felucca.wasm", None, original),
                ("bridge", "felucca-bridge.wasm", json.loads((staged / "recipe.json").read_text()), bridge)):
            blob = base64.b64encode((staged / file).read_bytes()).decode()
            durations, render_duration = [], []
            draws = []
            for _ in range(5):
                page = context.new_page()
                page.on("request", lambda r: requests.append(r.url) if not r.url.startswith("data:") else None)
                page.on("pageerror", lambda e: errors.append(str(e)))
                start = time.perf_counter()
                page.goto(page_url)
                for i in range(0, len(blob), 32768):
                    assert page.evaluate("part => FeluccaReplay.append(part)", blob[i:i + 32768])
                begin_render = time.perf_counter()
                returned = page.evaluate("([r,p])=>JSON.stringify(FeluccaReplay.render(r,p))", [route, receipt])
                render_duration.append((time.perf_counter() - begin_render) * 1000)
                durations.append((time.perf_counter() - start) * 1000)
                obj = json.loads(returned)
                frame = base64.b64decode(obj["frame"], validate=True)
                assert len(frame) == 115200 and sha(frame) == expected
                assert obj["source"] == "virtual-offline" and obj["live"] is False
                draws.append(obj["draws"])
                # Accumulation is reset by a completed request. A bogus input must not yield a prior frame.
                page.evaluate("FeluccaReplay.append('AAAA')")
                assert page.evaluate("FeluccaReplay.render('original', null)") is None
                page.close()
            # Instantiate separately once to measure initial linear memory, not browser RSS/peak.
            memory = context.new_page()
            memory.goto(page_url)
            linear = memory.evaluate("""b64 => {
                const b = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
                return new WebAssembly.Instance(new WebAssembly.Module(b)).exports.memory.buffer.byteLength;
            }""", blob)
            memory.close()
            stats.append({"route": route, "passes": 5, "draws": draws, "sha256": expected,
                          "linearMemoryInitialBytes": linear,
                          "medianNavigationToFrameMs": round(statistics.median(durations), 2),
                          "maxNavigationToFrameMs": round(max(durations), 2),
                          "medianRenderAndReturnMs": round(statistics.median(render_duration), 2)})
        assert not requests and not errors, (requests, errors)
        print(json.dumps({"chromium": browser.version, "runs": stats, "networkRequests": len(requests),
                          "pageErrors": len(errors), "scope": "Linux Chromium, not Android"},
                         ensure_ascii=False, indent=2))

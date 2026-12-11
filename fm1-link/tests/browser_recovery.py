"""Chromium recovery UI against real HTTP and simulated USB."""
import sys
import json
import threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright, expect
from recovery import Recovery
from test_recovery import Bridge, Monitor, profile
from web_gateway import Gateway

def main():
    now=[0];bridges=[];lock=threading.Lock()
    def factory(engine):
        b=Bridge();bridges.append(b);return b
    recovery=Recovery(profile(),factory,Monitor,now=lambda:now[0])
    recovery.step()
    now[0]=300_000_000
    def call(data):
        with lock:
            try: return {"ok":True,"state":recovery.command(data)}
            except ValueError as exc: return {"ok":False,"error":str(exc)}
    with Gateway(("127.0.0.1",0),"a"*43,call) as server:
        worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch(headless=True)
                page=browser.new_page(viewport={"width":390,"height":844},has_touch=True,is_mobile=True,accept_downloads=True)
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto("http://127.0.0.1:"+str(server.server_port))
                page.locator('[data-tab="monitor"]').click()
                expect(page.locator("#export-diagnostics")).to_be_disabled()
                page.locator('[data-tab="settings"]').click()
                page.locator("#token").fill("a"*43)
                page.locator("#connect").click()
                expect(page.locator("#connection")).to_have_text("Rearme requerido")
                page.locator('[data-tab="console"]').click()
                expect(page.locator('[data-action="start"]')).to_be_disabled()
                page.once("dialog",lambda d:d.accept())
                page.locator("#arm").click()
                expect(page.locator("#transport")).to_have_text("STOPPED")
                page.locator('[data-action="start"]').click()
                expect(page.locator("#transport")).to_have_text("RUNNING")
                with lock:
                    bridges[-1].broken=True
                    recovery.step()
                expect(page.locator("#transport")).to_have_text("ESPERANDO USB")
                expect(page.locator('[data-action="start"]')).to_be_disabled()
                with lock:
                    now[0]+=2_000_000_000
                    recovery.step()
                    now[0]+=300_000_000
                expect(page.locator("#transport")).to_have_text("REARME")
                expect(page.locator('[data-action="start"]')).to_be_disabled()
                assert not bridges[-1].sent
                page.once("dialog",lambda d:d.accept())
                page.locator("#arm").click()
                expect(page.locator("#transport")).to_have_text("STOPPED")
                assert not recovery.status()["running"]
                assert all(msg!=(0xFA,) for _,msg in bridges[-1].sent)
                page.locator('[data-tab="monitor"]').click()
                expect(page.locator("#export-diagnostics")).to_be_enabled()
                # Real gateway and worker session; simulated USB only.
                with lock:
                    b=bridges[-1]
                    previous=len(b.sent)
                    b.queue=[("minilab",(0x90,n,100)) for n in (64,67,72)]
                    b.queue += [("minilab",(0x91,n,100)) for n in (60,63,67,70)]
                    now[0]+=1
                    recovery.step()
                    assert b.sent[previous:]==[("fm1_a",(0x90,n,100)) for n in (64,67,72)]
                expect(page.locator("#harmony-bass")).to_have_text("E")
                expect(page.locator("#harmony-candidates")).to_contain_text("C · Mayor / bajo E")
                expect(page.locator("[data-pc].active")).to_have_count(3)
                page.locator("#harmony-channel").select_option("2")
                expect(page.locator("#harmony-candidates")).to_contain_text("C · Séptima menor")
                expect(page.locator("[data-pc].active")).to_have_count(4)
                with lock:
                    b.queue=[("minilab",(0xB1,64,127))]
                    now[0]+=1
                    recovery.step()
                expect(page.locator("#harmony-status")).to_contain_text("no fiable")
                expect(page.locator("#harmony-candidates li")).to_have_count(0)
                expect(page.locator("[data-pc].active")).to_have_count(0)
                page.locator("#harmony-channel").select_option("1")
                expect(page.locator("#harmony-candidates")).to_contain_text("C · Mayor / bajo E")
                print("PASS harmonic monitor: channel separation, exact candidates, no additional TX, abstention")
                with page.expect_download() as downloaded:
                    page.locator("#export-diagnostics").click()
                download=downloaded.value
                assert download.suggested_filename=="FM1-LINK-R22-diagnostic.json"
                raw=Path(download.path()).read_text()
                report=json.loads(raw)
                assert report["schema"]==1 and report["running"] is False
                assert report["recovery_state"]=="ready"
                assert report["worker_diagnostics"]["scope"]=="midi_worker_only"
                assert report["clock_timing"]["scope"]=="software_pre_send_dispatch"
                assert "a"*43 not in raw
                assert not {"token","routes","recent","recovery_reason","shutdown_errors","bindings","harmony"} & set(report)
                assert report["age_ms"]<=5000
                page.locator('[data-tab="settings"]').click()
                page.locator("#disconnect").click()
                page.locator('[data-tab="monitor"]').click()
                expect(page.locator("#export-diagnostics")).to_be_disabled()
                expect(page.locator("#harmony-status")).to_have_text("Sin observación disponible")
                expect(page.locator("#harmony-candidates li")).to_have_count(0)
                print("PASS Chromium R22 diagnostic export: confirmed state, allowlist, no token, disabled when disconnected")
                assert not errors,errors
                browser.close()
                print("PASS Chromium USB recovery: waiting, disarmed, manual arm, no automatic start")
        finally:
            server.shutdown();worker.join(2);recovery.close()

if __name__=="__main__":
    main()

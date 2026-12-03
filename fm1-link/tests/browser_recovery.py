"""Chromium recovery UI against real HTTP and simulated USB."""
import sys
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
                page=browser.new_page(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto("http://127.0.0.1:"+str(server.server_port))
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
                assert not errors,errors
                browser.close()
                print("PASS Chromium USB recovery: waiting, disarmed, manual arm, no automatic start")
        finally:
            server.shutdown();worker.join(2);recovery.close()

if __name__=="__main__":
    main()

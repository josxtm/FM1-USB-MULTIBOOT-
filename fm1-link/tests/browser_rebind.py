"""Chromium exercise of reassignment and cancellation against real HTTP handlers."""
import sys
import tempfile
import threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright,expect
from test_enroll_usb import sample,payload,TOKEN
from test_recovery import Bridge,Monitor,profile
from recovery import Recovery
from headless_session import save_config,read_config,begin_rebind,finish_rebind
from enroll_usb import enroll,EnrollmentGateway
from web_gateway import Gateway

def main():
    snap=sample()
    bindings=enroll(payload(snap),snap)
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as p:
        state=Path(tmp)
        save_config(state,bindings,profile())
        clock=[0]
        worker=Recovery(profile(),lambda engine:Bridge(),Monitor,now=lambda:clock[0])
        worker.step();clock[0]=300_000_000
        def call(data):
            try:return {"ok":True,"state":worker.command(data)}
            except ValueError as exc:return {"ok":False,"error":str(exc)}
        def rebind(rev):
            s=worker.command({"action":"prepare_rebind","expected_revision":rev})
            begin_rebind(state,s)
            return {"ok":True,"reassignment":True}
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
        with Gateway(("127.0.0.1",0),TOKEN,call,rebind=rebind) as server:
            port=server.server_port
            base="http://127.0.0.1:"+str(port)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                page.goto(base)
                page.locator('[data-tab="settings"]').click()
                page.locator("#token").fill(TOKEN)
                page.locator("#connect").click()
                expect(page.locator("#rebind")).to_be_enabled()
                page.once("dialog",lambda d:d.dismiss())
                page.locator("#rebind").click()
                assert read_config(state) is not None
                page.once("dialog",lambda d:d.accept())
                page.locator("#rebind").click()
                expect(page.locator("#notice")).to_contain_text("MIDI desconectado")
                assert read_config(state) is None
                assert worker.phase=="maintenance"
            finally:server.shutdown();thread.join(timeout=3)
        def unavailable_scan():raise OSError("ALSA unavailable")
        with EnrollmentGateway(("127.0.0.1",port),TOKEN,unavailable_scan,
                activate=lambda b:finish_rebind(state,b),cancel=lambda:finish_rebind(state)) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                page.goto(base)
                page.locator("#token").fill(TOKEN)
                page.locator("#scan").click()
                expect(page.locator("#status")).to_contain_text("USB scan unavailable")
                expect(page.locator("#cancel-rebind")).to_be_enabled()
                expect(page.locator("#activate")).to_be_disabled()
                page.once("dialog",lambda d:d.accept())
                page.locator("#cancel-rebind").click()
                expect(page.locator("#status")).to_contain_text("Asignaciones anteriores recuperadas")
                assert read_config(state)["bindings"]==bindings
                assert worker.phase=="maintenance"
            finally:server.shutdown();thread.join(timeout=3)
        browser.close()
        print("PASS Chromium USB reassignment: explicit maintenance, persistent pending state, cancel even with ALSA scan failure")
if __name__=="__main__":main()

"""Opt-in Chromium UI smoke test; real HTTP gateway, simulated MIDI session."""
import sys
import tempfile
import threading
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright, expect
from alsa_bridge import Session
from midi_engine import Engine, Clock, Route
from profile_store import DraftStore
from web_gateway import Gateway

TOKEN="a"*43

def main():
    sent=[]
    session=Session(Engine([Route("minilab","fm1_a",1,1),Route("minilab","fm1_b",2,2)],
                           "internal"),Clock(125),lambda d,m:sent.append((d,m)))
    session.start(time.monotonic_ns(),autoplay=False)
    def call(data):
        try:return {"ok":True,"state":session.command(data,time.monotonic_ns())}
        except ValueError as exc:return {"ok":False,"error":str(exc)}
    with tempfile.TemporaryDirectory() as tmp:
        store=DraftStore(tmp)
        with Gateway(("127.0.0.1",0),TOKEN,call,drafts=store) as server:
            worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
            url="http://127.0.0.1:"+str(server.server_port)
            try:
                with sync_playwright() as p:
                    browser=p.chromium.launch(headless=True)
                    for width,height,touch in [(1280,800,False),(390,844,True)]:
                        context=browser.new_context(viewport={"width":width,"height":height},has_touch=touch,is_mobile=touch)
                        page=context.new_page()
                        errors=[]
                        page.on("pageerror",lambda e:errors.append(str(e)))
                        page.goto(url)
                        expect(page.locator("#transport")).to_have_text("SIN DATOS")
                        expect(page.locator('[data-action="start"]')).to_be_disabled()
                        page.locator('[data-tab="settings"]').click()
                        page.locator("#token").fill(TOKEN)
                        page.locator("#connect").click()
                        expect(page.locator("#connection")).to_have_text("Sesión activa")
                        page.locator('[data-tab="console"]').click()
                        expect(page.locator("#transport")).to_have_text("STOPPED")
                        page.locator('[data-action="start"]').click()
                        expect(page.locator("#transport")).to_have_text("RUNNING")
                        page.locator('[data-action="stop"]').click()
                        expect(page.locator("#transport")).to_have_text("STOPPED")
                        page.locator("#bpm").fill("130")
                        page.locator("#apply-bpm").click()
                        expect(page.locator("#tempo")).to_have_text("130")
                        page.locator('[data-tab="nodes"]').click()
                        node=page.locator('[data-node="fm1_a"]')
                        expect(page.locator("#cables line")).to_have_count(3)
                        before=node.evaluate("(e)=>e.getBoundingClientRect().x")
                        node.focus();node.press("ArrowRight")
                        after=node.evaluate("(e)=>e.getBoundingClientRect().x")
                        assert after>before,(before,after)
                        if not touch:
                            box=node.bounding_box()
                            page.mouse.move(box["x"]+box["width"]/2,box["y"]+box["height"]/2)
                            page.mouse.down()
                            page.mouse.move(box["x"]+box["width"]/2+30,box["y"]+box["height"]/2-20,steps=6)
                            page.mouse.up()
                        saved=page.evaluate("JSON.parse(localStorage.getItem('fm1link.positions'))")
                        assert saved["fm1_a"]!=[23,82]
                        page.locator('[data-tab="matrix"]').click()
                        page.locator("#copy-active").click()
                        page.locator("#draft-bpm").fill("142")
                        page.locator("#stage-draft").click()
                        expect(page.locator("#draft-status")).to_contain_text("Borrador guardado")
                        assert store.read()["bpm"]==142
                        assert session.status()["bpm"]==130
                        page.once("dialog",lambda dialog:dialog.accept())
                        page.locator("#activate-draft").click()
                        expect(page.locator("#draft-status")).to_contain_text("Perfil aplicado")
                        assert session.status()["bpm"]==142
                        assert not session.status()["running"]
                        page.locator('[data-tab="profiles"]').click()
                        page.locator("#profile-name").fill("Prueba")
                        page.locator("#save-profile").click()
                        expect(page.locator("#profile-list option")).to_have_text("Prueba")
                        page.locator("#theme").click()
                        expect(page.locator("body")).to_have_class("light")
                        page.reload()
                        expect(page.locator("body")).to_have_class("light")
                        assert page.evaluate("JSON.parse(localStorage.getItem('fm1link.positions'))")==saved
                        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
                        assert not errors,errors
                        context.close()
                        print(f"PASS Chromium {width}x{height}, touch emulation={touch}: console, nodes, profile staging, persistence")
                    browser.close()
            finally:
                server.shutdown();worker.join(2)

if __name__=="__main__":
    main()

"""Verify explicit confirmation of persisted enrollment in a mobile browser."""
import sys
import threading
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from enroll_usb import EnrollmentGateway
from headless_session import save_config,read_config
from test_enroll_usb import sample,TOKEN,SELECT
from playwright.sync_api import sync_playwright

def main():
    snap=sample()
    with tempfile.TemporaryDirectory() as tmp:
        state=Path(tmp)
        def commit(bindings):
            save_config(state,bindings,{"master":"internal","bpm":125,"routes":[]})
        with EnrollmentGateway(("127.0.0.1",0),TOKEN,lambda:snap,activate=commit) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                with sync_playwright() as p:
                    browser=p.chromium.launch()
                    page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
                    page.goto("http://127.0.0.1:"+str(server.server_port))
                    assert not page.locator("#activate").is_visible()
                    page.locator("#token").fill(TOKEN)
                    page.locator("#scan").click()
                    page.locator("#minilab option[value='20:0']").wait_for(state="attached")
                    for role,ep in SELECT.items():page.locator("#"+role).select_option(ep)
                    page.once("dialog",lambda d:d.dismiss())
                    page.locator("#activate").click()
                    assert read_config(state) is None
                    page.once("dialog",lambda d:d.accept())
                    page.locator("#activate").click()
                    page.wait_for_function("document.querySelector('#status').textContent.includes('Sesión guardada')")
                    assert read_config(state)["bindings"]["fm1_b"]["slot"]=="1-1.3"
                    assert not page.locator("#activate").is_visible()
                    browser.close()
                    print("PASS Chromium headless enrollment: cancel, explicit commit, persistent disarmed session configuration")
            finally:server.shutdown();thread.join(timeout=3)
if __name__=="__main__":main()

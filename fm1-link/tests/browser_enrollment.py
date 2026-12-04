"""Browser test of the actual enrollment HTTP service using synthetic USB snapshot."""
import json
import sys
import threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from enroll_usb import EnrollmentGateway
from playwright.sync_api import sync_playwright
from test_enroll_usb import sample,TOKEN,SELECT

def main():
    snap=sample()
    with EnrollmentGateway(("127.0.0.1",0),TOKEN,lambda:snap) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,accept_downloads=True)
                page.goto("http://127.0.0.1:"+str(server.server_port))
                page.locator("#token").fill(TOKEN)
                page.locator("#scan").click()
                page.locator("#minilab option[value='20:0']").wait_for(state="attached")
                for role,ep in SELECT.items():page.locator("#"+role).select_option(ep)
                with page.expect_download() as downloaded:page.locator("#export").click()
                download=downloaded.value
                assert download.suggested_filename=="bindings.json"
                data=json.loads(Path(download.path()).read_text())
                assert data["fm1_b"]["slot"]=="1-1.3"
                assert page.locator("#result").is_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                snap[0]["22:0"]["generation"]="2"
                page.locator("#export").click()
                page.wait_for_function("document.querySelector('#status').textContent.includes('topology changed')")
                assert page.locator("#export").is_disabled()
                browser.close()
                print("PASS Chromium USB enrollment: mobile scan, binding export, stale snapshot rejection")
        finally:server.shutdown();thread.join(timeout=3)
if __name__=="__main__":main()

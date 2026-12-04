"""Real Chromium test of offline credential creation and download."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from commission_seed import validate,SEED_NAME
from playwright.sync_api import sync_playwright

def main():
    html=Path(__file__).resolve().parents[1]/"enrollment/prepare_sd.html"
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,
                              has_touch=True,accept_downloads=True,offline=True)
        page.goto(html.as_uri())
        assert page.locator("#download").is_disabled()
        generated=[]
        for channel in (1,11):
            page.locator("#channel").select_option(str(channel))
            page.locator("#generate").click()
            with page.expect_download() as downloaded:page.locator("#download").click()
            download=downloaded.value
            assert download.suggested_filename==SEED_NAME
            seed=validate(json.loads(Path(download.path()).read_text()))
            assert seed["channel"]==channel
            assert seed["wifi_psk"]==page.locator("#psk").input_value()
            assert seed["web_token"]==page.locator("#token").input_value()
            generated.append(seed)
        assert generated[0]["wifi_psk"]!=generated[1]["wifi_psk"]
        assert generated[0]["web_token"]!=generated[1]["web_token"]
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        browser.close()
        print("PASS Chromium offline SD seed: cryptographic generation, download and format validation")

if __name__=="__main__":main()

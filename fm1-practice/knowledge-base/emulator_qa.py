#!/usr/bin/env python3
"""Non-invasive browser QA. No hardware access, installer clicks or exercise certification."""
import argparse, asyncio, collections, csv, datetime, hashlib, json, re
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright, Error as BrowserError

# Adapters audited against the published gh-pages emulator HTML (not installer).
ADAPTERS={
 "hub:amb": ("https://charlesvestal.github.io/fm1-amb/emu/", "d6eb8b44e41e9da24b656cf3d1049a0e69a2b730"),
 "hub:loom": ("https://charlesvestal.github.io/fm1-loom/emu/", "36411706b9d1597b38a7a04e738f2eb01499e076"),
 "hub:sy1": ("https://fenderberg.github.io/fm1-sy1/emu/", "06341767b87ba3552aa5d4fe9ed76ad70dc68336")
}
PRIORITY=["AMB-1","LOOM-8","SY1","Skiff","Sillage","Sill","HYP-1","NACHTFAHRT","X0X","PERF-1","HADAL-1","BoopBox"]
BLOCK_HARDWARE="""(() => {
  for(const [k,v] of [['requestMIDIAccess',()=>Promise.reject(new Error('QA: hardware blocked'))],['usb',undefined],['serial',undefined],['hid',undefined],['bluetooth',undefined]]) {
    try{Object.defineProperty(navigator,k,{value:v,configurable:false});}catch(e){}
  }
})()"""
def norm(s): return ' '.join(str(s).casefold().split())
def safe_url(s):
    try:
        p=urlparse(s)
        return p.scheme=="https" and bool(p.hostname) and not p.username and not p.password and not re.match(r"^(localhost|127\.|10\.|192\.168\.|169\.254\.|172\.(1[6-9]|2[0-9]|3[01])\.|0\.|::)",p.hostname,re.I)
    except (ValueError,TypeError): return False
def select(snapshot,index,offset,limit):
    rows=snapshot["hub_rows"]+snapshot["external_rows"]
    assert len({r["key"] for r in rows})==len(rows)
    by_name=collections.Counter(norm(t["firmware"]) for t in index["tutorials"])
    rank={norm(n):i for i,n in enumerate(PRIORITY)}
    ordered=sorted((r for r in rows if safe_url(r.get("play",""))),key=lambda r:(rank.get(norm(r["name"]),999),not bool(by_name[norm(r["name"])]),-(r.get("installs") or 0),r["key"]))
    return rows,ordered,ordered[offset:offset+limit],by_name
def plan_fingerprint(catalogue_raw,index_raw,timeout,engine_raw):
    return {"schema":1,"catalogue_sha256":hashlib.sha256(catalogue_raw).hexdigest(),
            "index_sha256":hashlib.sha256(index_raw).hexdigest(),
            "engine_sha256":hashlib.sha256(engine_raw).hexdigest(),"timeout_seconds":timeout}

def resume_plan(ordered,chosen,previous,plan,retest=False):
    """Reuse only historical observations from an explicitly supplied identical plan."""
    prior={}
    if previous is not None:
        if previous.get("plan")!=plan:
            raise ValueError("resume plan differs or lacks fingerprints; start a fresh run")
        by_id={row["key"]:row for row in ordered}
        for result in previous["results"]:
            key=result.get("id")
            row=by_id.get(key)
            if (row is None or key in prior or result.get("firmware")!=row["name"]
                or result.get("catalogue_version")!=row.get("version")
                or result.get("url")!=row["play"]
                or result.get("physical")!="NOT_EXECUTED" or result.get("exercise")!="NOT_EXECUTED"
                or not result.get("observed_at_utc")):
                raise ValueError("invalid or duplicate historical QA result: "+str(key))
            prior[key]=result
    reusable={"PAGE_LOADED_ONLY","EMULATOR_FRAME_OBSERVED"}
    pending=[row for row in chosen if retest or row["key"] not in prior
             or prior[row["key"]].get("status") not in reusable
             or prior[row["key"]].get("errors")
             or prior[row["key"]].get("startup") in {"ADAPTER_MISMATCH","NO_FRAME_OBSERVED"}]
    return prior,pending

async def inspect(page):
    return await page.evaluate("""() => ({canvases:document.querySelectorAll('canvas').length,
      controls:document.querySelectorAll('button,[role=button],input,[role=slider]').length,
      emuFrame:typeof window.emuLast==='object' && window.emuLast!==null,
      status:(document.querySelector('#status')?.textContent||'').trim().slice(0,180),
      screen:!!document.querySelector('canvas#screen')})""")
async def screen_hash(page):
    try:
        data=await page.locator("canvas#screen").evaluate("(el)=>el.toDataURL()")
        return hashlib.sha256(data.encode()).hexdigest()
    except Exception: return None
async def probe(browser,row,sem,timeout):
    async with sem:
        result={"id":row["key"],"firmware":row["name"],"catalogue_version":row.get("version"),"url":row["play"],"physical":"NOT_EXECUTED","exercise":"NOT_EXECUTED","startup":"NOT_EXECUTED","controls":"NOT_EXECUTED","status":"ERROR","errors":[],"observed_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
        context=await browser.new_context(accept_downloads=False,service_workers="block",viewport={"width":1280,"height":800})
        await context.add_init_script(BLOCK_HARDWARE)
        async def guard(route):
            q=route.request
            if q.method not in ("GET","HEAD","OPTIONS") or not safe_url(q.url) or re.search(r"\.fwsc(?:$|[?#])",q.url,re.I):
                await route.abort()
            else: await route.continue_()
        await context.route("**/*",guard)
        page=await context.new_page()
        page.on("pageerror",lambda e:result["errors"].append(str(e)[:350]))
        try:
            response=await page.goto(row["play"],wait_until="domcontentloaded",timeout=timeout)
            result["http"]=response.status if response else None
            result["final_url"]=page.url
            if not response or response.status>=400:
                result["status"]="HTTP_ERROR";return result
            result["status"]="PAGE_LOADED_ONLY"
            await page.wait_for_timeout(1000)
            result["signals"]=await inspect(page)
            # Only these three exact published URLs are authorised for startup/navigation.
            adapter=next((a for a in ADAPTERS.values() if a[0]==row["play"]),None)
            if adapter and page.url.rstrip("/")==adapter[0].rstrip("/"):
                result["adapter_source_sha"]=adapter[1]
                go=page.locator("#go")
                if await go.count()==1 and await go.inner_text() == "Switch on" and await page.locator("canvas#screen").count()==1:
                    await go.click(timeout=4000)
                    try:
                        await page.wait_for_function("window.emuLast && document.querySelector('#controls') && !document.querySelector('#controls').hasAttribute('inert')",timeout=timeout)
                        result["startup"]="FRAME_RECEIVED"
                        before=await screen_hash(page)
                        result["screen_before_sha256"]=before
                        # Safe virtual HOME / FX navigation only, not SAVE, REC, RESET or install.
                        outcomes=[]
                        for label in ["FX","HOME"]:
                            el=page.locator("#controls").get_by_role("button",name=label,exact=True)
                            if await el.count()!=1:
                                outcomes.append({"control":label,"status":"SELECTOR_UNAVAILABLE"});continue
                            prev=await screen_hash(page)
                            await el.focus()
                            await page.keyboard.down("Space")
                            await page.wait_for_timeout(120)
                            await page.keyboard.up("Space")
                            await page.wait_for_timeout(350)
                            after=await screen_hash(page)
                            outcomes.append({"control":label,"status":"INPUT_SENT","before":prev,"after":after,"changed":bool(prev and after and prev!=after)})
                        result["control_results"]=outcomes
                        result["controls"]="INPUT_SENT" if any(o["status"]=="INPUT_SENT" for o in outcomes) else "NOT_EXECUTED"
                        result["status"]="EMULATOR_FRAME_OBSERVED"
                        result["signals_after"]=await inspect(page)
                    except Exception as e:
                        result["startup"]="NO_FRAME_OBSERVED";result["errors"].append(str(e)[:350]);result["status"]="STARTUP_NOT_CONFIRMED"
                else: result["startup"]="ADAPTER_MISMATCH"
        except Exception as e:
            result["errors"].append(str(e)[:350])
        finally: await context.close()
        return result
async def probe_resilient(browser,row,sem,timeout):
    """Retry only a failed read before any panel input; isolate browser failures."""
    attempts=[]
    for number in (1,2):
        try:
            result=await probe(browser,row,sem,timeout)
        except BrowserError as exc:
            # Unknown point of failure: never replay an action in this case.
            result={"id":row["key"],"firmware":row["name"],
                    "catalogue_version":row.get("version"),"url":row["play"],
                    "physical":"NOT_EXECUTED","exercise":"NOT_EXECUTED",
                    "startup":"NOT_CONFIRMED","controls":"NOT_CONFIRMED","status":"ERROR",
                    "errors":[str(exc)[:350]],
                    "observed_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
        attempts.append({"attempt":number,"status":result["status"],"http":result.get("http"),
                         "errors":list(result.get("errors",[]))})
        if not (number==1 and result["status"]=="HTTP_ERROR"
                and result.get("http") in (502,504)
                and result.get("startup")=="NOT_EXECUTED"
                and result.get("controls")=="NOT_EXECUTED"):
            break
    result["attempts"]=attempts
    return result

async def main(a):
    catalogue_raw=a.catalogue.read_bytes();index_raw=a.index.read_bytes()
    snap=json.loads(catalogue_raw);idx=json.loads(index_raw)
    rows,ordered,chosen,by_name=select(snap,idx,a.offset,a.limit)
    plan=plan_fingerprint(catalogue_raw,index_raw,a.timeout,Path(__file__).read_bytes())
    previous=json.loads(a.resume.read_bytes()) if a.resume else None
    prior,pending=resume_plan(ordered,chosen,previous,plan,a.retest)
    fresh=[]
    if pending:
        async with async_playwright() as p:
            browser=await p.chromium.launch(headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
            sem=asyncio.Semaphore(a.concurrency)
            fresh=await asyncio.gather(*(probe_resilient(browser,r,sem,a.timeout*1000) for r in pending))
            await browser.close()
    fresh_ids={r["id"] for r in fresh}
    result_map={**prior,**{r["id"]:r for r in fresh}}
    results=[{**result_map[key],"observation_origin":"current_run" if key in fresh_ids else "historical_resume"}
             for key in sorted(result_map)]
    matrix=[]
    for r in rows:
        rr=result_map.get(r["key"],{})
        matrix.append({"id":r["key"],"firmware":r["name"],"version":r.get("version"),"url":r.get("play",""),"tutorials":by_name[norm(r["name"])],"browser_status":rr.get("status","PENDING" if safe_url(r.get("play","")) else "NO_CATALOGUE_LINK"),"startup":rr.get("startup","NOT_EXECUTED"),"controls":rr.get("controls","NOT_EXECUTED"),"exercise":"NOT_EXECUTED","physical":"NOT_EXECUTED"})
    summary={"catalogue_date":snap["updated"],"timestamp_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"catalogue_entries":len(rows),"announced_emulators":len(ordered),"tested_urls":len(results),"probed_this_run":len(fresh),"historical_observations":len(results)-len(fresh),"selected_reused":len(chosen)-len(pending),"plan":plan,"status_counts":dict(collections.Counter(r["status"] for r in results)),"exercises_executed":0,"physical_tests":0,"limits":"Page loaded != emulator started. Frame observed != verified sound. Input sent and screen change do not certify the musical exercise. Version is catalogue metadata, not detected runtime version. Historical resume results retain their original observation date and do not establish remote freshness. No physical hardware. No persistent third-party data or screenshots.","results":results,"matrix":matrix}
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/"emulator-qa.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (a.out/"emulator-matrix.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(matrix[0]),delimiter=";");w.writeheader();w.writerows(matrix)
    print(json.dumps({k:v for k,v in summary.items() if k not in ("results","matrix")},ensure_ascii=False))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("catalogue","index","out"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--offset",type=int,default=0);p.add_argument("--limit",type=int,default=12);p.add_argument("--timeout",type=int,default=25);p.add_argument("--concurrency",type=int,default=3);p.add_argument("--resume",type=Path);p.add_argument("--retest",action="store_true",help="Reprobe the selected batch even when a historical observation exists")
    a=p.parse_args()
    if a.offset<0 or not 1<=a.limit<=40 or not 1<=a.concurrency<=3 or not 5<=a.timeout<=60: p.error("batch limits")
    asyncio.run(main(a))

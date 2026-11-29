#!/usr/bin/env python3
"""Find documentation candidates in public repository trees; no firmware downloads."""
import argparse, datetime, json, os, re, time, urllib.request, urllib.error
from pathlib import Path
from urllib.parse import quote
REPO=re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
MANUAL=re.compile(r"(?:^|[/_. -])(?:manual|quickstart|quick.start|user.guide|userguide|handbook|controls|tutorial|guide|getting.started|documentation|instructions)(?:$|[/_. -])",re.I)
README=re.compile(r"(?:^|/)readme(?:[._-][^/]*)?$",re.I)
EXT=re.compile(r"\.(?:md|markdown|rst|txt|html?|pdf|adoc)$",re.I)
def candidates(tree):
    hits=[]
    for item in tree:
        p=item.get("path","")
        if item.get("type")!="blob" or not EXT.search(p): continue
        if re.search(r"(^|/)(?:node_modules|vendor|third_party|third-party|external|deps|sdk|toolchain|build|dist|\.git)(/|$)",p,re.I): continue
        if MANUAL.search(p): kind="archivo candidato a manual/guía"
        elif README.search(p) and (p.count("/")<=1): kind="README candidato"
        else: continue
        hits.append({"path":p,"kind":kind,"sha":item.get("sha")})
    return sorted(hits,key=lambda h:(h["kind"]=="README candidato",len(h["path"]),h["path"]))[:40]
def request(repo, token):
    u="https://api.github.com/repos/"+repo+"/git/trees/HEAD?recursive=1"
    req=urllib.request.Request(u,headers={"Accept":"application/vnd.github+json","User-Agent":"FM1-PRACTICE-Documentation/0.5","Authorization":"Bearer "+token} if token else {"Accept":"application/vnd.github+json","User-Agent":"FM1-PRACTICE-Documentation/0.5"})
    with urllib.request.urlopen(req,timeout=25) as res:
        return json.load(res),res.headers.get("X-RateLimit-Remaining")
def main():
    p=argparse.ArgumentParser();p.add_argument("--catalogue",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--limit",type=int,default=499);p.add_argument("--resume",type=Path);a=p.parse_args()
    data=json.loads(a.catalogue.read_text());rows=data["hub_rows"]+data["external_rows"]; token=os.environ.get("GITHUB_TOKEN",""); repos=sorted({r["repo"] for r in rows if REPO.fullmatch(r.get("repo",""))},key=str.casefold)
    previous=json.loads(a.resume.read_text()).get("repositories",{}) if a.resume and a.resume.exists() else {}
    # Retry temporary errors, but retain successful observations.
    results={k:v for k,v in previous.items() if k in repos and v.get("status")=="tree_checked"}
    attempted=0; blocked=None
    for repo in repos:
        if repo in results: continue
        if attempted>=a.limit: break
        attempted+=1
        try:
            body,remaining=request(repo,token)
            if not isinstance(body.get("tree"),list): raise ValueError("unexpected response")
            results[repo]={"status":"tree_checked","truncated":bool(body.get("truncated")),"tree_sha":body.get("sha"),"candidates":candidates(body["tree"])}
            if remaining is not None and int(remaining)<10:
                blocked="rate-limit reserve";break
        except urllib.error.HTTPError as e:
            results[repo]={"status":"http_error","code":e.code}
            if e.code in (403,429): blocked="rate limit or access restriction";break
        except (OSError,ValueError) as e:
            results[repo]={"status":"error","message":str(e)[:200]}
        time.sleep(0.15)
    output={"schema":1,"checked_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"catalogue_date":data.get("updated"),"entries":len(rows),"repositories_total":len(repos),"attempted_this_run":attempted,"stop_reason":blocked,"repositories":results,"entries_map":[{"id":r["key"],"firmware":r["name"],"repo":r.get("repo"),"scan_status":results.get(r.get("repo"),{}).get("status","not_checked")} for r in rows],"limitations":"Names of files only. No content read, no manual certified, no firmware downloaded. A missing candidate does not imply no manual exists; web pages, wikis, PDF links, videos and truncated trees may contain more."}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n");print(json.dumps({"entries":len(rows),"repositories":len(repos),"checked":sum(x["status"]=="tree_checked" for x in results.values()),"attempted":attempted,"candidate_repos":sum(bool(x.get("candidates")) for x in results.values()),"stop_reason":blocked}))
if __name__=="__main__":main()

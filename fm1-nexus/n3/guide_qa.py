#!/usr/bin/env python3
"""N3-R0: bounded, read-only static review of standalone FM1 guide packages."""
from collections import Counter
import html.parser
import io
import json
from pathlib import Path
import re
import stat
import sys
import unicodedata
from urllib.parse import unquote
import zipfile
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import nexus as n
MAX_ZIP=64*1024**2
MAX_MEMBER=32*1024**2
MAX_TOTAL=128*1024**2
GESTURES={"ROT_CW","ROT_CCW","PRESS","HOLD","DOUBLE","CHORD","SEQUENCE",
          "ROT_UNSPECIFIED","OBSERVE","REFERENCE","CONDITIONAL"}
VOID={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
CSS_URL=re.compile(r"url\s*\(\s*(['\"]?)(.*?)\1\s*\)",re.I|re.S)
class Structure(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids=Counter();self.anchors=[]; self.stack=[];self.cards=[]
        self.c=Counter();self.gestures=Counter()
        self.media=Counter()
    def ref(self,v):
        v=v.strip()
        if not v:return
        if v.startswith("#"):
            self.anchors.append(unquote(v[1:]));return
        if v.lower().startswith("data:"):
            self.c["embedded_data_references"]+=1
            header=v.split(",",1)[0].lower()
            if header.startswith(("data:image/","data:audio/","data:video/")):
                self.media[header.split(";",1)[0].split("/",1)[0]]+=1
            if "," not in v:self.c["malformed_data_reference_indicators"]+=1
            return
        self.c["nonembedded_resource_references"]+=1
    def css(self,v):
        n.need(len(v)<=2*1024**2,"CSS static scan budget")
        self.c["css_import_indicators"]+=len(re.findall(r"@import\b",v,re.I))
        for m in CSS_URL.finditer(v):self.ref(m.group(2))
    def handle_starttag(self,tag,items):
        self.c["elements"]+=1
        n.need(self.c["elements"]<=500000 and len(self.stack)<=256,"HTML structural budget")
        a=dict(items); cls=set((a.get("class") or "").split())
        if len(items)!=len(a):self.c["duplicate_attribute_indicators"]+=1
        if a.get("id"):self.ids[a["id"]]+=1
        if tag=="html":self.c["html_tags"]+=1
        if tag=="title":self.c["title_tags"]+=1
        if tag=="script":self.c["script_tags"]+=1
        if tag in {"iframe","object","embed","base","form"}:self.c["interactive_or_external_context_tags"]+=1
        if tag=="meta" and (a.get("http-equiv") or "").lower()=="refresh":self.c["refresh_indicators"]+=1
        if a.get("id")=="leyenda-gestos":self.c["legend_anchors"]+=1
        if a.get("data-gesture-legend-version")=="1.0":self.c["version_marked_panels"]+=1
        if "lg-step-actions" in cls:self.c["action_groups"]+=1
        if "lg-action" in cls:
            g=a.get("data-gesture")
            self.gestures[g if g in GESTURES else "UNKNOWN"]+=1
            card={"icon":False,"control":False,"detail":False}
            self.cards.append(card)
        else:card=None
        current=card if card is not None else next((x[2] for x in reversed(self.stack) if x[2] is not None),None)
        if current is not None:
            current["icon"]|="lg-icon" in cls
            current["control"]|="lg-action-control" in cls
            current["detail"]|="lg-action-detail" in cls
        for k,v in items:
            if k.startswith("on"):self.c["inline_event_attributes"]+=1
            if not v:continue
            if k=="style":self.css(v)
            elif k=="srcset":self.c["srcset_manual_review"]+=1
            elif k in {"src","href","xlink:href","poster","data","action","formaction","background"}:
                if tag in {"a","area"} and k=="href" and not v.startswith("#"):
                    self.c["nonfragment_navigation_links"]+=1
                    if v.lstrip().lower().startswith("javascript:"): self.c["script_navigation_indicators"]+=1
                else:self.ref(v)
        if tag not in VOID:self.stack.append((tag,cls,current))
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                del self.stack[i:];break
    def handle_data(self,data):
        if self.stack and self.stack[-1][0]=="style":self.css(data)
        if self.stack and self.stack[-1][0]=="title" and data.strip():self.c["nonempty_title_text"]+=1
        if any(x[0]=="script" or x[0]=="style" for x in self.stack):return
        if "leyenda gestos v1.0" in " ".join(data.lower().split()):self.c["legend_title_text"]+=1

def html_review(raw):
    p=Structure();p.feed(raw.decode("utf-8-sig"));p.close()
    n.need(p.c["html_tags"]>0 and p.c["nonempty_title_text"]>0,"complete HTML required")
    c=p.c
    result={k:c[k] for k in ("legend_anchors","legend_title_text","version_marked_panels",
        "action_groups","embedded_data_references","nonembedded_resource_references",
        "nonfragment_navigation_links","script_tags","inline_event_attributes","css_import_indicators",
        "srcset_manual_review","interactive_or_external_context_tags","refresh_indicators",
        "malformed_data_reference_indicators","duplicate_attribute_indicators","script_navigation_indicators")}
    result.update(action_cards=len(p.cards),gesture_counts=dict(sorted(p.gestures.items())),
        cards_missing_icon_control_or_detail=sum(not all(x.values()) for x in p.cards),
        duplicate_id_count=sum(v>1 for v in p.ids.values()),
        missing_fragment_count=sum(bool(x) and x not in p.ids for x in p.anchors),
        embedded_media_reference_counts=dict(p.media),bytes=len(raw),sha256=n.digest(raw))
    result["gesture_structure"] = "MARKERS_PRESENT" if (
        c["legend_anchors"]==1 and c["legend_title_text"] and c["version_marked_panels"] and
        c["action_groups"] and p.cards and not p.gestures["UNKNOWN"] and
        not result["cards_missing_icon_control_or_detail"]) else "REVIEW_REQUIRED"
    result["resource_indicators"]="REVIEW_REQUIRED" if any(result[k] for k in (
        "nonembedded_resource_references","css_import_indicators","srcset_manual_review","script_tags",
        "inline_event_attributes","interactive_or_external_context_tags","refresh_indicators",
        "malformed_data_reference_indicators","script_navigation_indicators")) else "NO_DETECTED_INDICATORS"
    return result

def package_review(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        records=z.infolist()
        n.need(1<=len(records)<=16,"ZIP entry count")
        names=set();total=0
        for m in records:
            name=m.filename
            # A collection is one root HTML per guide. No extraction or nested paths.
            key=unicodedata.normalize("NFC",name).casefold()
            n.need(name==m.orig_filename and len(name)<=240 and "/" not in name and "\\" not in name and
                   not any(ord(ch)<32 for ch in name) and not name.startswith(".") and
                   key.endswith(".html") and key not in names and not m.is_dir(),"ZIP member naming")
            names.add(key)
            mode=(m.external_attr>>16)&0o170000
            n.need(mode in (0,stat.S_IFREG) and not m.flag_bits&1 and
                   m.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),"ZIP member type")
            n.need(0<m.file_size<=MAX_MEMBER,"ZIP member size")
            total+=m.file_size
            n.need(total<=MAX_TOTAL,"ZIP total size")
        # A complete read checks CRC, no writes/extraction or rendering.
        guides=[]
        for i,m in enumerate(records,1):
            with z.open(m) as f:raw_html=f.read(MAX_MEMBER+1)
            n.need(len(raw_html)==m.file_size,"ZIP member length")
            guides.append({"ordinal":i,**html_review(raw_html)})
    return {"package_sha256":n.digest(raw),"package_bytes":len(raw),"guide_count":len(guides),
            "root_html_only":True,"crc":"VERIFIED","guides":guides}

def main(argv=None):
    try:
        p=n.Parser(description=__doc__);p.add_argument("--workspace",required=True)
        p.add_argument("kind",choices=["html","zip"]);p.add_argument("file");a=p.parse_args(argv)
        raw=n.bounded_read(a.workspace,a.file,MAX_MEMBER if a.kind=="html" else MAX_ZIP)
        data=html_review(raw) if a.kind=="html" else package_review(raw)
        out={"status":"STATIC_INSPECTED","kind":a.kind,"result":data};code=0
    except n.Blocked:
        out={"status":"BLOCKED","reason":"validated local reader unavailable"};code=3
    except (n.Rejected, ValueError, OSError, UnicodeError, zipfile.BadZipFile,zlib.error,RuntimeError,NotImplementedError,RecursionError):
        out={"status":"REJECTED","reason":"invalid, unsupported or inaccessible input"};code=2
    out.update(schema="fm1.nexus.guide-qa/v1",version="0.3.0-dev",
               rendering="NOT_EXECUTED",offline_runtime="NOT_CERTIFIED",
               firmware_accuracy="NOT_CERTIFIED",media_authenticity="NOT_CERTIFIED")
    print(json.dumps(out,sort_keys=True,ensure_ascii=True,allow_nan=False));return code
if __name__=="__main__":raise SystemExit(main())

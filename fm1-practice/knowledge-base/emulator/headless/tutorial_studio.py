"""FM1 Tutorial Studio: lossless LCD export using the existing native Session."""
import base64
import hashlib
import json
import struct
import zlib
import time
import html
from pathlib import Path

def digest(data):
    return hashlib.sha256(data).hexdigest()

def png_rgba(w, h, rgba):
    if (w, h, len(rgba)) != (240, 240, 240*240*4):
        raise ValueError("Unexpected LCD format")
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data)&0xffffffff)
    rows = b"".join(b"\x00"+rgba[y*w*4:(y+1)*w*4] for y in range(h))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(rows))+chunk(b"IEND",b"")

class Tutorial:
    def __init__(self, session, output):
        self.session = session
        self.output = Path(output)
        self.output.mkdir(mode=0o700, parents=True, exist_ok=False)
        self.frames = {}
        self.steps = []

    def capture(self, label, action=None):
        value = self.session.call("getLcd")
        rgba = base64.b64decode(value["data"], validate=True)
        png = png_rgba(value["w"],value["h"],rgba)
        key = digest(rgba)
        if key not in self.frames:
            name = key+".png"
            (self.output/name).write_bytes(png)
            self.frames[key] = {"file":name,"rgba_sha256":key,"png_sha256":digest(png),"width":240,"height":240}
        self.steps.append({"label":label,"action":action,"frame":key})
        return key

    def button(self, label, button_id, ms=100, settle=0.5):
        if type(button_id) is not int or not 0<=button_id<=13 or type(ms) is not int or not 1<=ms<=500 or not 0<=settle<=2:
            raise ValueError("Invalid bounded virtual input")
        action={"method":"pressButton","id":button_id,"ms":ms,"button":("OCT-","OCT+","FX","SCL","ENV","LFO","EDIT","GLO","HOME","SAVE","ARP","SEQ","PLAY","REC")[button_id]}
        self.session.call("pressButton",id=button_id,ms=ms)
        time.sleep(settle)
        return self.capture(label,action)

    def finish(self):
        manifest={"schema":"fm1.tutorial/v1","source":"emulator_rpc_getLcd","display":"single_rpc_lcd_240x240","coverage":"scripted_partial","firmware_sha256":self.session.expected_sha,"frames":self.frames,"steps":self.steps}
        (self.output/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        sections=[]
        for i,s in enumerate(self.steps,1):
            frame=self.frames[s["frame"]]
            sections.append(f'<section><h2>{i}. {html.escape(s["label"])}</h2><p>{html.escape(str(s["action"] or "Captura inicial"))}</p><img width="240" height="240" src="{frame["file"]}" alt="LCD emulado"></section>')
        (self.output/"tutorial.html").write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>FM1 Tutorial</title><style>body{font:16px sans-serif;max-width:760px;margin:2em auto;padding:1em}img{image-rendering:pixelated}section{break-inside:avoid;margin-bottom:2em}</style><h1>FM1 — recorrido virtual</h1><p>Cobertura parcial; superficie LCD RPC sin identificación física.</p>'+"".join(sections)+"</html>",encoding="utf-8")
        return manifest

def main():
    import argparse
    from fm1_lab import Session, FELUCCA_SHA
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine",required=True)
    p.add_argument("--firmware",required=True)
    p.add_argument("--root",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--trusted-lab",action="store_true",required=True)
    args=p.parse_args()
    with Session(args.engine,args.firmware,FELUCCA_SHA,args.root) as session:
        time.sleep(2)
        tutorial=Tutorial(session,args.output)
        tutorial.capture("Estado inicial tras arranque")
        tutorial.button("Estado después del botón virtual 7",7)
    manifest=tutorial.finish()
    from fm1_lab import sha
    manifest["engine_sha256"]=sha(session.engine)
    manifest["rpc_log_sha256"]=sha(session.directory/"rpc.json")
    manifest["engine_log_sha256"]=sha(session.directory/"engine.log")
    (tutorial.output/"rpc.json").write_bytes((session.directory/"rpc.json").read_bytes())
    (tutorial.output/"engine.log").write_bytes((session.directory/"engine.log").read_bytes())
    (tutorial.output/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")

if __name__=="__main__":
    main()

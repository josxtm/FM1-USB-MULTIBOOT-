"""Offline PPM receipt importer; never launches an emulator.
Only accepts a completed shot receipt from the pinned native controller.
Integrity checks are not independent attestation of execution.
"""
import json
import re
from pathlib import Path
from tutorial_studio import png_rgba, digest

HEADER = b"P6\n240 240\n255\n"
ENGINE = "dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6"
FIRMWARE = "fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe"
KEYS = "2000:7,2100:7^,3500:8,3600:8^"
DURATION = 4500

def convert_ppm(raw):
    if not raw.startswith(HEADER) or len(raw)!=len(HEADER)+240*240*3:
        raise ValueError("Invalid native LCD PPM")
    rgb=raw[len(HEADER):]
    rgba=bytearray(b"\xff"*(240*240*4))
    for channel in range(3):
        rgba[channel::4]=rgb[channel::3]
    return bytes(rgba)

def import_shot(source, output):
    source,output=Path(source),Path(output)
    receipt=(source/"manifest.json").read_bytes()
    m=json.loads(receipt)
    if (m.get("mode"),m.get("engine_sha256"),m.get("firmware_sha256"),m.get("exit"),m.get("duration_ms"),m.get("keys"),m.get("usb")) != ("FULL_SYSTEM",ENGINE,FIRMWARE,0,DURATION,KEYS,False):
        raise ValueError("Unexpected shot receipt")
    files=m["files"]
    names=sorted(n for n in files if re.fullmatch(r"frames/[0-9]{6}\.ppm",n))
    if len(names) != (DURATION+15)//16 or names != [f"frames/{i:06}.ppm" for i in range(len(names))]:
        raise ValueError("Incomplete or noncontiguous frame series")
    def checked(name):
        p=source/name
        if p.is_symlink() or not p.resolve().is_relative_to(source.resolve()):
            raise ValueError("Unsafe path")
        raw=p.read_bytes()
        if files[name] != {"bytes":len(raw),"sha256":digest(raw)}:
            raise ValueError("Artifact digest mismatch: "+name)
        return raw
    log=checked("engine.log")
    final=checked("work/lcd.ppm")
    convert_ppm(final)
    frames={}
    timeline=[]
    images={}
    for i,name in enumerate(names):
        rgba=convert_ppm(checked(name))
        key=digest(rgba)
        if key not in frames:
            png=png_rgba(240,240,rgba)
            frames[key]={"file":key+".png","png_sha256":digest(png),"first_frame":i}
            images[key]=png
        if not timeline or timeline[-1]["frame"]!=key:
            timeline.append({"frame":key,"index":i,"nominal_ms":16*i})
    output.mkdir(mode=0o700,parents=True,exist_ok=False)
    for k,png in images.items():
        (output/frames[k]["file"]).write_bytes(png)
    (output/"shot-manifest.json").write_bytes(receipt)
    (output/"engine.log").write_bytes(log)
    (output/"final.ppm").write_bytes(final)
    result={"schema":"fm1.tutorial.shot/v1","status":"RECEIPT_INTEGRITY_VERIFIED","execution_attestation":"not_independently_verified","coverage":"scripted_partial","engine_sha256":ENGINE,"firmware_sha256":FIRMWARE,"source_receipt_sha256":digest(receipt),"source_log_sha256":digest(log),"final_ppm_sha256":digest(final),"scheduled_actions":[{"ms":2000,"button":"GLO"},{"ms":3500,"button":"HOME"}],"frames":frames,"transitions":timeline,"frame_count":len(names)}
    (output/"manifest.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("output")
    a=p.parse_args()
    import_shot(a.source,a.output)

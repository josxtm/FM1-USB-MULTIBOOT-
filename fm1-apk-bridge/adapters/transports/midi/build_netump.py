"""Stage pinned upstream source (no network, no runtime, no privileged operations)."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("netump",type=Path)
    cli.add_argument("bebsdk",type=Path)
    cli.add_argument("output",type=Path)
    a=cli.parse_args()
    lock=json.loads(Path(__file__).with_name("netump-lock.json").read_text())
    output=a.output.resolve()
    if output.exists():
        raise SystemExit("output must not exist")
    verified=[]
    for dep,root in zip(lock["dependencies"],[a.netump,a.bebsdk]):
        for name,expected in dep["files"].items():
            f=root/name
            if f.is_symlink() or not f.is_file():
                raise SystemExit("missing or symlink: "+str(f))
            data=f.read_bytes()
            blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
            if blob!=expected:
                raise SystemExit("blob mismatch: "+str(f))
            verified.append((dep["repo"].split("/")[-1],name,data))
    output.mkdir(parents=True,mode=0o700,exist_ok=False)
    for folder,name,data in verified:
        dst=output/folder/name
        dst.parent.mkdir(exist_ok=True)
        dst.write_bytes(data)
    n=output/"NetUMP"
    b=output/"BEBSDK"
    commands=[]
    objects=[]
    for file in [n/"UMP_Transcoder.c",n/"NetUMP.cpp",n/"NetUMP_SessionProtocol.cpp",b/"network.cpp",b/"CThread.cpp",b/"SystemSleep.cpp"]:
        obj=output/(file.stem+".o")
        compiler="gcc" if file.suffix==".c" else "g++"
        command=[compiler,"-c","-O2","-Wall","-Wextra","-D__TARGET_LINUX__","-pthread","-I",str(n),"-I",str(b),str(file),"-o",str(obj)]
        commands.append(command)
        subprocess.run(command,check=True)
        objects.append(str(obj))
    command=["ar","rcs",str(output/"libfab-netump.a"),*objects]
    commands.append(command)
    subprocess.run(command,check=True)
    artifact=output/"libfab-netump.a"
    (output/"build.json").write_text(json.dumps(dict(status="COMPILED_STATIC_ONLY",commands=commands,verified_source_count=len(verified),sha256=hashlib.sha256(artifact.read_bytes()).hexdigest()),indent=2)+"\n")
    print("COMPILED_STATIC_ONLY",artifact)

if __name__=="__main__":
    main()

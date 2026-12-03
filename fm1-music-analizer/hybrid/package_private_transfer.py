"""Build a reproducible public-code-only handoff ZIP, never includes private data."""
import argparse,hashlib,io,os,tempfile,zipfile
from pathlib import Path
FILES=('PRIVATE-TRANSFER.md','private_integrator.py','stability.py','tests/test_private_integrator.py','V278-INTEGRATION.md')
def build(output):
    root=Path(__file__).resolve().parent; output=Path(output)
    if output.exists(): raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-transfer-',delete=False) as f:
            temp=Path(f.name)
            with zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED) as z:
                for name in FILES:
                    info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
                    z.writestr(info,(root/name).read_bytes())
            f.flush();os.fsync(f.fileno())
        os.link(temp,output)
    finally:
        if temp is not None:temp.unlink(missing_ok=True)
    return hashlib.sha256(output.read_bytes()).hexdigest()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output');a=p.parse_args();print(build(a.output))

"""Reproducible cold start from pinned upstream assets; no hardware or GUI."""
import argparse, hashlib, json, os, tempfile, time, urllib.request
from pathlib import Path
from fm1_lab import ENGINE_SHA, FELUCCA_SHA, Session, sha, shot
from managed_lab import prepare

ASSETS = (
    ('fm1-emu-0.6.0-linux-x86_64.tar.gz', 3039602, ENGINE_SHA,
     'https://github.com/joakimeriksson/fm1-emu/releases/download/v0.6.0/fm1-emu-0.6.0-linux-x86_64.tar.gz'),
    ('felucca-1.8.4.fwsc', 610286, FELUCCA_SHA,
     'https://github.com/hugelton/Felucca/releases/download/v1.8.4/felucca-1.8.4.fwsc'),
)

def acquire(cache, sources, online=False):
    cache = Path(cache); cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    results = []
    for (name, size, digest, url), source in zip(ASSETS, sources, strict=True):
        target = cache / name
        if target.exists():
            if target.stat().st_size != size or sha(target) != digest:
                raise ValueError(f'cache identity mismatch: {name}')
        else:
            if source is None and not online:
                raise FileNotFoundError(f'input unavailable: {name}; use verified local source or --online on connected worker')
            with tempfile.NamedTemporaryFile(dir=cache, delete=False) as tmp:
                part = Path(tmp.name)
                try:
                    stream = Path(source).open('rb') if source is not None else urllib.request.urlopen(url, timeout=15)
                    with stream:
                        data = stream.read(size + 1)
                    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                        raise ValueError(f'input identity mismatch: {name}')
                    tmp.write(data); tmp.flush(); os.fsync(tmp.fileno())
                    part.chmod(0o400)
                    os.link(part, target)  # fail rather than overwrite a concurrent cache entry
                finally:
                    part.unlink(missing_ok=True)
        results.append(target)
    return results

def require(condition, message):
    if not condition: raise RuntimeError(message)

def coldstart(root, archive=None, firmware=None, online=False):
    root = Path(root).resolve(); root.mkdir(mode=0o700, parents=True, exist_ok=False)
    archive, firmware = acquire(root/'assets', (archive, firmware), online)
    engine, fw = prepare(archive, firmware, root/'inputs')
    with Session(engine, fw, FELUCCA_SHA, root/'sessions') as session:
        time.sleep(2)
        info = session.call('getInfo'); require(not info['halted'], 'firmware halted')
        lcd = session.lcd()
        before = session.call('lcdHash')['hash']
        session.call('pressButton', id=7, ms=100); time.sleep(.5)
        after = session.call('lcdHash')['hash']; require(before != after, 'no LCD response')
    rpc = json.loads((session.directory/'rpc.json').read_text())
    require(rpc['exit'] == 0 and rpc['graceful'], 'unclean shutdown')
    d, rc = shot(engine, fw, FELUCCA_SHA, root/'sessions', duration=2200, usb=True, keys='', usb_events=((1000,bytes.fromhex('f07d0102f7')),(1200,bytes.fromhex('f07d464c05001df7'))))
    require(rc == 0, 'USB scenario failed')
    log = (d/'engine.log').read_text()
    require('2 packets out, 1 in' in log and 'f0 7d 46 4c 05 00 1d 0d 01 40 40 40 10 40 4c 45 4e 00 00 f7' in log, 'missing expected SysEx response')
    require((d/'usb.raw').stat().st_size > 0, 'missing USB PCM')
    report = {'schema':1,'result':'PASS','mode':'FULL_SYSTEM','engine_archive_sha256':sha(archive),'firmware_sha256':sha(firmware),'lcd_before':before,'lcd_after':after,'lcd':lcd,'rpc_exit':rpc['exit'],'usb_exit':rc,'usb_pcm_bytes':(d/'usb.raw').stat().st_size,'rpc_evidence':str(session.directory.relative_to(root)),'usb_evidence':str(d.relative_to(root))}
    (root/'coldstart.json').write_text(json.dumps(report,indent=2)+'\n'); return report

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--root',required=True); p.add_argument('--archive'); p.add_argument('--firmware'); p.add_argument('--online',action='store_true'); a=p.parse_args()
    print(json.dumps(coldstart(a.root,a.archive,a.firmware,a.online),indent=2))

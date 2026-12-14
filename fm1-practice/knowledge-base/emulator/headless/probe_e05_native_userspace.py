"""Fixed public-input experiment. Never accepts arbitrary remote requests.
The original native engine and firmware are not modified or redistributed.
"""
import hashlib, json, os, re, subprocess, sys, tarfile, urllib.request
from pathlib import Path

BASE = 'https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/'
DIR = 'fm1-practice/knowledge-base/emulator/headless/'
INSTALL = '8ddaec49ab615c72578ae74770f0e79f5d1acab1'
MANIFEST_SHA = 'f7a5f3ada5712587304954dc01d2917a929e4e85812127f9bd6ed0f977fae46c'
PILOT_COMMIT = '4db2dae6759d62a360117ac09f2c60350c49d080'
PILOT_SHA = 'f9a999cdc05939307736f328c66c39b6703b214491b4bd241e5968f45afe25b6'
ARCHIVE_SHA = '68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0'
ENGINE_SHA = 'dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
FW_SHA = 'fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe'


def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, msg):
    if not ok: raise RuntimeError(msg)

def get(url, limit, pin=None, size=None):
    with urllib.request.urlopen(url,timeout=35) as f:
        require(f.geturl().startswith('https://'), 'non-HTTPS redirect')
        raw=f.read(limit+1)
    require(0<len(raw)<=limit and (size is None or len(raw)==size), 'input size')
    if pin: require(sha(raw)==pin,'input digest')
    return raw

def main():
    root=Path(sys.argv[1]).resolve(); usr=Path(sys.argv[2]).resolve()
    require(root.is_dir() and not any(root.iterdir()), 'fresh work root')
    require((usr/'bin/python3').is_file(), 'userspace Python missing')
    code=root/'code'; code.mkdir(mode=0o700)
    doc=json.loads(get(BASE+INSTALL+'/'+DIR+'execution-install-manifest.json',65536,MANIFEST_SHA))
    require(doc['source_commit']=='c86e7376dcfc55b1f08a5616231648d2db8c4be0','source pin')
    for name,item in doc['files'].items():
        require(re.fullmatch(r'[A-Za-z0-9_.-]+',name) and name not in {'.','..'},'filename')
        raw=get(BASE+doc['source_commit']+'/'+DIR+name,item['bytes'],item['sha256'],item['bytes'])
        (code/name).write_bytes(raw)
    print('INSTALL_INVENTORY_VERIFIED',len(doc['files']),flush=True)
    sys.path.insert(0,str(code))
    import lab_native, lab_dispatch, lab_contract
    original=lab_native.sandbox
    def sandbox(work,mounts):
        args=original(work,mounts)
        pos=args.index('--ro-bind')
        require(args[pos+1:pos+3]==['/usr','/usr'],'unexpected original mount')
        args[pos+1]=str(usr)
        return args
    lab_native.sandbox=sandbox
    # Test the exact native worker mount shape before staging any engine.
    test=root/'sandbox-test'; test.mkdir()
    cmd=sandbox(test,{})+['--','/usr/bin/python3','-B','-c',
        'import hashlib,os,sys; print("USERSPACE",sys.version.split()[0],os.confstr("CS_GNU_LIBC_VERSION")); assert hasattr(hashlib,"file_digest")']
    subprocess.run(cmd,check=True,timeout=20)
    # Fetch the two public upstream releases directly, no third-party binaries rehosted.
    archive=root/'engine.tar.gz'
    archive.write_bytes(get('https://github.com/joakimeriksson/fm1-emu/releases/download/v0.6.0/fm1-emu-0.6.0-linux-x86_64.tar.gz',3039602,ARCHIVE_SHA,3039602))
    fw=root/'input.fwsc'
    fw.write_bytes(get('https://github.com/hugelton/Felucca/releases/download/v1.8.4/felucca-1.8.4.fwsc',610286,FW_SHA,610286)); fw.chmod(0o400)
    engine=root/'fm1-live'
    with tarfile.open(archive,'r:gz') as t:
        m=t.getmember('fm1-emu-0.6.0-linux-x86_64/fm1-live')
        require(m.isfile() and 0<m.size<16000000,'engine member')
        data=t.extractfile(m).read()
    require(sha(data)==ENGINE_SHA,'engine pin'); engine.write_bytes(data); engine.chmod(0o500)
    # Resolve dynamic libraries inside the isolated userspace, not on the host.
    cmd=sandbox(test,{'/inputs/fm1-live':engine})+['--','/lib64/ld-linux-x86-64.so.2','--list','/inputs/fm1-live']
    subprocess.run(cmd,check=True,timeout=20)
    request=json.loads(get(BASE+PILOT_COMMIT+'/'+DIR+'evidence/FWI-PILOT-001/pilot-request.json',65536))
    require(sha(canonical(request))==PILOT_SHA,'pilot pin')
    require(lab_contract.plan(request)['request_sha256']==PILOT_SHA,'contract pin')
    capture=root/'capture'
    result=lab_dispatch.dispatch(request,capture,engine,fw,trusted_lab=True)
    if result.get('status')!='CAPTURE_VERIFIED':
        print('DISPATCH_STATUS',result.get('status'),result.get('reason'),flush=True)
        for log in ('worker.log','engine.log'):
            p=capture/'run'/log
            if p.is_file(): print('PUBLIC_TEST_DIAGNOSTIC',log,p.read_text(errors='replace')[-2500:],flush=True)
        raise RuntimeError('dispatch failed')
    # Fresh process with original pinned dispatcher, re-read only.
    q=capture/'request.json'
    verify=subprocess.run([sys.executable,'-B',str(code/'lab_dispatch.py'),str(q),'--root',str(capture),'--verify-only'],capture_output=True,check=True,timeout=30)
    readback=json.loads(verify.stdout)
    require(readback==result,'receipt reread mismatch')
    receipt=(capture/'receipt.json').read_bytes()
    caps=result['capabilities']
    print('FM1_PUBLIC_NATIVE_RESULT',json.dumps({'status':'CAPTURE_VERIFIED','request_sha256':PILOT_SHA,'receipt_sha256':sha(receipt),
        'profile':request['profile'],'capabilities':{k:v['status'] for k,v in caps.items()},
        'lcd':{k:caps['lcd.ppm'][k] for k in ('width','height')},'audio':{k:caps['usb.audio.in.s16le'].get(k) for k in ('frames','channels','rate_hz')},
        'isolation':result['isolation'],'independent_reread':True,'engine_sha256':sha(engine.read_bytes()),'firmware_sha256':sha(fw.read_bytes())},sort_keys=True),flush=True)

if __name__=='__main__': main()

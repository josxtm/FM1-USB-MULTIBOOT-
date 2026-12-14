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

def prepare(root, usr):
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
    return code,doc,engine,fw,request

# Trusted one-off subprocess adapter: only the read-only /usr mount differs from
# the pinned dispatcher. No new firmware, arbitrary paths from consumers or network.
ENTRY = r'''
import runpy,sys
from pathlib import Path
lab,usr=sys.argv[1:3]
sys.argv=[str(Path(lab)/'lab_dispatch.py'),*sys.argv[3:]]
sys.path.insert(0,lab)
import lab_native
original=lab_native.sandbox
def sandbox(work,mounts):
    args=original(work,mounts)
    pos=args.index('--ro-bind')
    if args[pos+1:pos+3]!=['/usr','/usr']: raise RuntimeError('mount shape')
    args[pos+1]=usr
    return args
lab_native.sandbox=sandbox
runpy.run_path(sys.argv[0],run_name='__main__')
'''

def main():
    import socket,time,tempfile,signal,hmac
    root=Path(sys.argv[1]).resolve(); usr=Path(sys.argv[2]).resolve()
    code,doc,engine,fw,pilot=prepare(root,usr)
    from execution_queue import Queue,PIN
    from execution_admission import Admission,Approval,Denied
    from execution_worker import LocalRuntime,run_one
    from lab_contract import plan,example,KIT_SHA256
    require(os.getuid()>0,'nonroot lab operator required')
    objects=root/'objects'; runs=root/'runs'
    objects.mkdir(mode=0o700); runs.mkdir(mode=0o700)
    for pin,path in ((ENGINE_SHA,engine),(FW_SHA,fw)): os.link(path,objects/pin)
    bridge=root/'entry.py'; bridge.write_text(ENTRY); bridge.chmod(0o400)
    def preflight(lab,pin,request):
        return (pin==PIN and lab==code and request['profile']=='native-felucca-184'
            and {p.name for p in code.iterdir()}==set(doc['files'])
            and all((code/name).stat().st_size==item['bytes'] and sha((code/name).read_bytes())==item['sha256']
                    for name,item in doc['files'].items()))
    class Runtime(LocalRuntime):
        def command(self,args,wasm):
            require(not wasm,'native experiment only')
            cmd=[sys.executable,'-I','-B',str(bridge),str(code),str(usr),*map(str,args)]
            with tempfile.TemporaryFile(dir=runs) as out,tempfile.TemporaryFile(dir=runs) as err:
                p=subprocess.Popen(cmd,cwd=code,env={'PATH':'/usr/bin:/bin','LANG':'C','TZ':'UTC'},
                    stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
                try: p.wait(timeout=120)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid,signal.SIGKILL); p.wait(timeout=5); raise
                out.seek(0); raw=out.read(1024*1024+1)
                require(len(raw)<=1024*1024,'response quota')
                return p.returncode,json.loads(raw)
    runtime=Runtime(code,objects,runs,PIN,KIT_SHA256,preflight)
    bundles={}
    now=int(time.time())
    requests={'fwi-001':pilot,'screen':example('native-felucca-184')}
    envelopes={name:dict(request_id='public-pilot-'+name,attempt=1,lab_commit=PIN,expires=now+900,request=req)
               for name,req in requests.items()}
    approvals={(name,e['request_id'],e['attempt']):Approval(sha(canonical(e)),now,'one-off-'+name)
               for name,e in envelopes.items()}
    def audit(item):
        with (root/'audit.jsonl').open('ab') as out:
            out.write(canonical(item)+b'\n');out.flush();os.fsync(out.fileno())
    def authorize(job,req):
        key=job['consumer'],job['request_id'],job['attempt']
        approval=approvals.get(key)
        if not approval: return False
        envelope=dict(request_id=job['request_id'],attempt=job['attempt'],lab_commit=job['lab_commit'],expires=job['expires'],request=req)
        return (approval.valid_from<=int(time.time())<job['expires']
                and hmac.compare_digest(approval.envelope_sha256,sha(canonical(envelope))))
    def open_queue(): return Queue(root/'queue.db',plan,requests)
    q=open_queue()
    # Test operator maps its own kernel UID in separate sessions, not real remote
    # module identities. The actual FWI request is immutable; SCREEN is a fixture.
    def admission(name):
        return Admission(q,{os.getuid():name},{k:v for k,v in approvals.items() if k[0]==name},record_admission=audit)
    # Use one connected AF_UNIX pair for each actual adapter call.
    def invoke(name,method,*args):
        a,b=socket.socketpair()
        with a,b: return getattr(admission(name),method)(a,*args)
    try:
        for name,e in envelopes.items():
            raw=canonical(e)
            require(invoke(name,'submit',raw)['state']=='pending','admission')
            require(invoke(name,'submit',raw)['state']=='pending','duplicate')
            tampered=dict(e,expires=e['expires']+1)
            try: invoke(name,'submit',canonical(tampered))
            except Denied: pass
            else: raise RuntimeError('tampered approval accepted')
        require(q.db.execute('SELECT count(*) FROM jobs').fetchone()[0]==2,'duplicate rows')
        first=run_one(q,runtime,authorize)
        require(first=='verified','first job '+str(first))
        q.close();q=open_queue() # durable SQLite re-open inside one hosted job only
        require(invoke('fwi-001','status',envelopes['fwi-001']['request_id'],1)['state']=='verified','first persisted')
        require(run_one(q,runtime,authorize)=='verified','second job')
        require(run_one(q,runtime,authorize) is None,'unexpected third job')
        summaries={}
        for name,e in envelopes.items():
            state=invoke(name,'status',e['request_id'],1)
            require(state['state']=='verified','return state')
            require(invoke(name,'submit',canonical(e))['state']=='verified','terminal duplicate')
            candidates=[p for p in runs.iterdir() if (p/'receipt.sha256').is_file() and (p/'receipt.sha256').read_text().strip()==state['receipt_sha256']]
            require(len(candidates)==1,'receipt identity')
            receipt=(candidates[0]/'capture/receipt.json').read_bytes()
            r=json.loads(receipt)
            require(sha(receipt)==state['receipt_sha256'] and r['request_sha256']==sha(canonical(e['request'])),'result link')
            bundles[name]=capture_public(candidates[0],name,r,e['request'],receipt)
            summaries[name]={'request_sha256':r['request_sha256'],'receipt_sha256':state['receipt_sha256'],
              'capabilities':{k:v['status'] for k,v in r['capabilities'].items()},'state':state['state'],
              'scope':'ORIGINAL_FWI_REQUEST' if name=='fwi-001' else 'DIRECTION_SCREEN_FIXTURE'}
        require(invoke('screen','status',envelopes['fwi-001']['request_id'],1) is None,'cross-consumer status')
        export_public(bundles,Path(os.environ['RUNNER_TEMP'])/'fm1-public-captures.zip')
        print('FM1_REAL_QUEUE_RESULT',json.dumps({'status':'PASS_REAL_QUEUE_LAB','jobs':summaries,
          'duplicate':'NO_NEW_CLAIM','tampered_approval':'REJECTED','sqlite_reopen':'PASS',
          'remote_identity':'NOT_TESTED','independent_consumer_ack':'NOT_TESTED','cross_runner_durability':'NOT_TESTED'},sort_keys=True),flush=True)
    finally: q.close()


# Export exclusively the two fixed public synthetic fixtures. No runtime inputs,
# private flash, credentials, personal MIDI, raw unrestricted log, or user content.
PUBLIC = {
    'fwi-001': ('f9a999cdc05939307736f328c66c39b6703b214491b4bd241e5968f45afe25b6','a871321ffb33a0e6240e4dfbe78b28a7bef10c569585842ca6d2d9dd9da3f312',{'lcd.ppm':'work/lcd.ppm','usb.audio.in.s16le':'usb.raw'}),
    'screen': ('bdf8a0f85775a4dd0eb335029c84fa00b4ef50ae80b8cd52017f7371e2cfb083','2ec4abfa0359dd295b8685a1de387a06bed38a2754be61b8d8f252800982d468',{'lcd.ppm':'work/lcd.ppm'}),
}

def capture_public(base,name,r,q,receipt):
    request_pin,receipt_pin,allowed=PUBLIC[name]
    require(sha(canonical(q))==request_pin and sha(receipt)==receipt_pin,'fixed public fixture pin')
    require(r['status']=='CAPTURE_VERIFIED' and r['request_sha256']==request_pin,'receipt identity')
    out={'request.json':canonical(q),'receipt.json':receipt}
    for cap,rel in allowed.items():
        meta=r['capabilities'][cap]['artifact']
        p=base/'capture/run'/rel
        require(meta['path']==rel and p.is_file() and not p.is_symlink(),'capture path')
        raw=p.read_bytes()
        require(len(raw)==meta['bytes'] and sha(raw)==meta['sha256'],'capture hash')
        out['lcd.ppm' if cap=='lcd.ppm' else 'audio.s16le']=raw
    return out

def export_public(bundles,path):
    import zipfile
    require(set(bundles)==set(PUBLIC),'bundle set')
    files={name+'/'+n:raw for name,group in bundles.items() for n,raw in group.items()}
    manifest={'schema':'fm1.public.synthetic.capture/v1','classification':'PUBLIC_FIXED_SYNTHETIC_ONLY',
        'run_id':os.environ['GITHUB_RUN_ID'],'files':{n:{'bytes':len(raw),'sha256':sha(raw)} for n,raw in files.items()}}
    with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n,raw in files.items(): z.writestr(n,raw)
        z.writestr('manifest.json',canonical(manifest))
    print('FM1_PUBLIC_CAPTURE_EXPORT',json.dumps({'bytes':path.stat().st_size,'sha256':sha(path.read_bytes()),'members':len(files)+1},sort_keys=True),flush=True)

def verify_export(path):
    import zipfile
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names))==8 and z.testzip() is None,'ZIP CRC/member count')
        manifest=json.loads(z.read('manifest.json'))
        require(manifest['schema']=='fm1.public.synthetic.capture/v1' and manifest['classification']=='PUBLIC_FIXED_SYNTHETIC_ONLY','classification')
        require(manifest['run_id']==os.environ['GITHUB_RUN_ID'],'run identity')
        allowed={'manifest.json'}
        for name,(request_pin,receipt_pin,caps) in PUBLIC.items():
            pre=name+'/'
            q=z.read(pre+'request.json'); rec=z.read(pre+'receipt.json')
            require(sha(q)==request_pin and sha(rec)==receipt_pin,'independent request and receipt pins')
            r=json.loads(rec); require(r['status']=='CAPTURE_VERIFIED' and r['request_sha256']==request_pin,'receipt identity')
            allowed.update({pre+'request.json',pre+'receipt.json'})
            for cap in caps:
                filename='lcd.ppm' if cap=='lcd.ppm' else 'audio.s16le'
                member=pre+filename; allowed.add(member)
                raw=z.read(member); a=r['capabilities'][cap]['artifact']
                require(len(raw)==a['bytes'] and sha(raw)==a['sha256'],'independent capture hash')
                if cap=='lcd.ppm': require(raw.startswith(b'P6\n240 240\n255\n') and len(raw)==172815,'LCD format')
                else: require(len(raw)==r['capabilities'][cap]['frames']*4,'PCM length')
        require(set(names)==allowed and set(manifest['files'])==allowed-{'manifest.json'},'exact allowlist')
        for n,a in manifest['files'].items():
            raw=z.read(n);require(a=={'bytes':len(raw),'sha256':sha(raw)},'manifest member')
    print('FM1_PUBLIC_CAPTURE_READBACK',json.dumps({'status':'PASS','members':len(names),'zip_sha256':sha(path.read_bytes()),'run_id':manifest['run_id']},sort_keys=True),flush=True)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--verify-export': verify_export(Path(sys.argv[2]))
    else: main()

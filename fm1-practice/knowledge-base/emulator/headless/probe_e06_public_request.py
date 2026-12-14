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
    consumer,request,request_pin,commit=load_public_request()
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
    require(plan(request)['request_sha256']==request_pin,'request contract pin')
    require(request['profile']=='native-felucca-184' and request['duration_ms']<=3000,'public lab scope')
    now=int(time.time())
    e=dict(request_id='public-'+request_pin[:32],attempt=1,lab_commit=PIN,expires=now+900,request=request)
    approval=Approval(sha(canonical(e)),now,'one-off-public-operator')
    key=(consumer,e['request_id'],1)
    def audit(item):
        with (root/'audit.jsonl').open('ab') as out:
            out.write(canonical(item)+b'\n');out.flush();os.fsync(out.fileno())
    def authorize(job,req):
        envelope=dict(request_id=job['request_id'],attempt=job['attempt'],lab_commit=job['lab_commit'],expires=job['expires'],request=req)
        return (job['consumer']==consumer and (consumer,job['request_id'],job['attempt'])==key
            and approval.valid_from<=int(time.time())<job['expires']
            and hmac.compare_digest(approval.envelope_sha256,sha(canonical(envelope))))
    q=Queue(root/'queue.db',plan,{consumer})
    try:
        adm=Admission(q,{os.getuid():consumer},{key:approval},record_admission=audit)
        def invoke(method,*args):
            a,b=socket.socketpair()
            with a,b: return getattr(adm,method)(a,*args)
        require(invoke('submit',canonical(e))['state']=='pending','submit')
        require(invoke('submit',canonical(e))['state']=='pending','duplicate')
        require(q.db.execute('SELECT count(*) FROM jobs').fetchone()[0]==1,'duplicate row')
        require(run_one(q,runtime,authorize)=='verified','worker execution')
        status=invoke('status',e['request_id'],1)
        require(status['state']=='verified','return')
        require(invoke('submit',canonical(e))['state']=='verified' and run_one(q,runtime,authorize) is None,'terminal duplicate')
        found=[p for p in runs.iterdir() if (p/'receipt.sha256').is_file() and (p/'receipt.sha256').read_text().strip()==status['receipt_sha256']]
        require(len(found)==1,'receipt identity')
        raw=(found[0]/'capture/receipt.json').read_bytes()
        r=json.loads(raw)
        require(sha(raw)==status['receipt_sha256'] and r['request_sha256']==request_pin,'receipt pin')
        export_public_lcd(found[0],consumer,request,request_pin,commit,raw,status['receipt_sha256'])
        print('FM1_PUBLIC_REQUEST_RESULT',json.dumps({'status':'CAPTURE_VERIFIED','consumer_label':consumer,
          'source_commit':commit,'request_sha256':request_pin,'receipt_sha256':sha(raw),
          'profile':request['profile'],'capabilities':{k:v['status'] for k,v in r['capabilities'].items()},
          'operator_scope':'SAME_AUTHORIZED_REPO_OPERATOR_NOT_REMOTE_IDENTITY',
          'duplicate_within_job':'NO_NEW_CLAIM','cross_runner_durability':'NOT_CERTIFIED',
          'run_id':os.environ['GITHUB_RUN_ID']},sort_keys=True),flush=True)
    finally: q.close()


def export_public_lcd(base,consumer,request,pin,commit,receipt,receipt_pin):
    """Export only public, event-free, LCD-only boot fixtures. Never export logs/flash."""
    import zipfile
    if request.get('events') != [] or request.get('capabilities') != ['lcd.ppm']:
        return
    require(consumer in {'screen','fwi-001'} and request['profile']=='native-felucca-184'
            and request['mode']=='FULL_SYSTEM' and request['subject_sha256']==FW_SHA
            and request['engine_sha256']==ENGINE_SHA,'public LCD scope')
    q=canonical(request); r=json.loads(receipt)
    require(sha(q)==pin and sha(receipt)==receipt_pin and len(receipt)<=65536
            and r['request_sha256']==pin and r['status']=='CAPTURE_VERIFIED','export receipt identity')
    cap=r['capabilities']['lcd.ppm']; meta=cap['artifact']
    require(cap['status']=='CAPTURE_VERIFIED' and meta['path']=='work/lcd.ppm','LCD capture status')
    root=base/'capture/run'; p=root/'work/lcd.ppm'
    require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve())
            and p.stat().st_size==172815,'LCD path/size')
    raw=p.read_bytes()
    require(raw.startswith(b'P6\n240 240\n255\n') and len(raw)==meta['bytes']
            and sha(raw)==meta['sha256'],'LCD format/hash')
    files={'request.json':q,'receipt.json':receipt,'lcd.ppm':raw}
    manifest={'schema':'fm1.public.lcd.capture/v1','classification':'PUBLIC_EVENT_FREE_LCD_ONLY',
              'consumer':consumer,'source_commit':commit,'run_id':os.environ['GITHUB_RUN_ID'],
              'request_sha256':pin,'receipt_sha256':receipt_pin,
              'files':{n:{'bytes':len(b),'sha256':sha(b)} for n,b in files.items()}}
    dest=Path(os.environ['RUNNER_TEMP'])/'fm1-public-lcd.zip'
    with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n,b in files.items(): z.writestr(n,b)
        z.writestr('manifest.json',canonical(manifest))
    with zipfile.ZipFile(dest) as z:
        require(set(z.namelist())==set(files)|{'manifest.json'} and z.testzip() is None,'export CRC')
        require(all(z.read(n)==b for n,b in files.items()),'export readback')
        require(z.read('manifest.json')==canonical(manifest),'manifest readback')
    print('FM1_PUBLIC_LCD_EXPORT',json.dumps({'sha256':sha(dest.read_bytes()),'bytes':dest.stat().st_size,
          'request_sha256':pin,'receipt_sha256':receipt_pin,'lcd_sha256':sha(raw)},sort_keys=True),flush=True)

def load_public_request():
    repo='josxtm/FM1-USB-MULTIBOOT-'
    branch='refs/heads/test/fm1-e06-public-request'
    require(os.environ.get('GITHUB_REPOSITORY')==repo and os.environ.get('GITHUB_REF')==branch
        and os.environ.get('GITHUB_EVENT_NAME')=='push'
        and (os.environ.get('GITHUB_ACTOR'), os.environ.get('GITHUB_ACTOR_ID')) in {
            ('javiermansoloredo','365654905'), ('josxtm','5718144')}
        and os.environ.get('GITHUB_RUN_ATTEMPT')=='1','unapproved test trigger')
    event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_bytes())
    before,after=event['before'],event['after']
    require(event['ref']==branch and after==os.environ.get('GITHUB_SHA')
        and all(re.fullmatch(r'[0-9a-f]{40}',x) and x!='0'*40 for x in (before,after))
        and event.get('forced') is False and not event.get('deleted'),'push identity')
    compare=json.loads(get('https://api.github.com/repos/'+repo+'/compare/'+before+'...'+after,2*1024*1024))
    require(compare['status']=='ahead' and compare['ahead_by']==1 and len(compare['files'])==1,'one commit and one file required')
    f=compare['files'][0]; name=f['filename']
    match=re.fullmatch(re.escape(DIR)+'public-requests/(fwi-001|screen)/([0-9a-f]{64})[.]json',name)
    require(f['status']=='added' and match is not None,'only a new pinned public request')
    consumer,pin=match.groups()
    def unique(pairs):
        out={}
        for k,v in pairs:
            require(k not in out,'duplicate JSON field')
            out[k]=v
        return out
    doc=json.loads(get(BASE+after+'/'+name,65536),object_pairs_hook=unique)
    require(type(doc) is dict and set(doc)=={'schema','consumer','request_sha256','request'}
        and doc['schema']=='fm1.execution.public-request/v1' and doc['consumer']==consumer
        and doc['request_sha256']==pin and type(doc['request']) is dict
        and sha(canonical(doc['request']))==pin,'request envelope identity')
    require(doc['request'].get('profile')=='native-felucca-184','public profile only')
    print('PUBLIC_REQUEST_ADMITTED',consumer,pin,after,flush=True)
    return consumer,doc['request'],pin,after

if __name__=='__main__': main()

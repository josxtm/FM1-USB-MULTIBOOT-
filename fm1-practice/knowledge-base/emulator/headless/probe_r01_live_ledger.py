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
    consumer,request,request_pin,commit,job_id,claim=load_public_request()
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
        import zipfile
        expected={'screen':'2ec4abfa0359dd295b8685a1de387a06bed38a2754be61b8d8f252800982d468','fwi-001':'a871321ffb33a0e6240e4dfbe78b28a7bef10c569585842ca6d2d9dd9da3f312'}
        require(sha(raw)==expected[consumer],'fixed receipt pin')
        members={'request.json':canonical(request),'receipt.json':raw}
        caps={'lcd.ppm':('work/lcd.ppm','lcd.ppm')}
        if consumer=='fwi-001': caps['usb.audio.in.s16le']=('usb.raw','audio.s16le')
        for cap,(rel,name) in caps.items():
            meta=r['capabilities'][cap]['artifact']
            p=found[0]/'capture/run'/rel
            require(meta['path']==rel and p.is_file() and not p.is_symlink(),'capture path')
            data=p.read_bytes()
            require(len(data)==meta['bytes'] and sha(data)==meta['sha256'],'capture hash')
            members[name]=data
        manifest={'schema':'fm1.public.ledger.capture/v1','classification':'PUBLIC_FIXED_SYNTHETIC_ONLY',
          'job':job_id,'claim':claim,'run_id':os.environ['GITHUB_RUN_ID'],'request_sha256':request_pin,
          'receipt_sha256':sha(raw),'files':{n:{'bytes':len(v),'sha256':sha(v)} for n,v in members.items()}}
        archive=Path(os.environ['RUNNER_TEMP'])/'fm1-ledger-capture.zip'
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
            for n,v in members.items(): z.writestr(n,v)
            z.writestr('manifest.json',canonical(manifest))
        with zipfile.ZipFile(archive) as z:
            require(z.testzip() is None and set(z.namelist())==set(members)|{'manifest.json'},'export integrity')
            require(all(z.read(n)==v for n,v in members.items()),'export reread')
        print('FM1_LEDGER_CAPTURE_EXPORT',json.dumps({'job':job_id,'inner_sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size},sort_keys=True),flush=True)
        print('FM1_PUBLIC_REQUEST_RESULT',json.dumps({'status':'CAPTURE_VERIFIED','consumer_label':consumer,
          'source_commit':commit,'request_sha256':request_pin,'receipt_sha256':sha(raw),
          'profile':request['profile'],'capabilities':{k:v['status'] for k,v in r['capabilities'].items()},
          'operator_scope':'SAME_AUTHORIZED_REPO_OPERATOR_NOT_REMOTE_IDENTITY',
          'duplicate_within_job':'NO_NEW_CLAIM','cross_runner_durability':'NOT_CERTIFIED',
          'run_id':os.environ['GITHUB_RUN_ID'],'ledger_job':job_id,'ledger_claim':claim},sort_keys=True),flush=True)
    finally: q.close()

def load_public_request():
    repo='josxtm/FM1-USB-MULTIBOOT-'
    branch='refs/heads/test/fm1-r01-live-ledger'
    require(os.environ.get('GITHUB_REPOSITORY')==repo and os.environ.get('GITHUB_REF')==branch
        and os.environ.get('GITHUB_EVENT_NAME')=='push' and os.environ.get('GITHUB_ACTOR')=='javiermansoloredo'
        and os.environ.get('GITHUB_RUN_ATTEMPT')=='1','unapproved test trigger')
    event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_bytes())
    before,after=event['before'],event['after']
    require(event['ref']==branch and after==os.environ.get('GITHUB_SHA')
        and all(re.fullmatch(r'[0-9a-f]{40}',x) and x!='0'*40 for x in (before,after))
        and event.get('forced') is False and not event.get('deleted'),'push identity')
    compare=json.loads(get('https://api.github.com/repos/'+repo+'/compare/'+before+'...'+after,2*1024*1024))
    require(compare['status']=='ahead' and compare['ahead_by']==1 and len(compare['files'])==1,'one commit one file')
    f=compare['files'][0]; name=f['filename']
    match=re.fullmatch(re.escape(DIR)+'ledger-dispatch/([0-9a-f]{64})-1[.]json',name)
    require(f['status']=='added' and match is not None,'only new dispatch')
    job_id=match.group(1)
    def unique(pairs):
        out={}
        for k,v in pairs:
            require(k not in out,'duplicate JSON field')
            out[k]=v
        return out
    doc=json.loads(get(BASE+after+'/'+name,65536),object_pairs_hook=unique)
    require(type(doc) is dict and set(doc)=={'schema','consumer','request_sha256','request','job_id','claim','ledger_blob'}
        and doc['schema']=='fm1.execution.ledger-dispatch/v1' and doc['job_id']==job_id,'dispatch identity')
    consumer=doc['consumer']; pin=doc['request_sha256']; claim=doc['claim']
    allowed={'screen':'bdf8a0f85775a4dd0eb335029c84fa00b4ef50ae80b8cd52017f7371e2cfb083','fwi-001':PILOT_SHA}
    require(allowed.get(consumer)==pin and type(doc['request']) is dict and sha(canonical(doc['request']))==pin,'fixed fixture pin')
    ledger=get(BASE+before+'/'+DIR+'live-ledger.jsonl',1024*1024)
    require(hashlib.sha1(b'blob '+str(len(ledger)).encode()+b'\0'+ledger).hexdigest()==doc['ledger_blob'],'ledger version')
    reducer=get(BASE+'5748e6bba89e7198ef2867bfaa8f8f9f1c098414/'+DIR+'execution_ledger.mjs',65536)
    require(hashlib.sha1(b'blob '+str(len(reducer)).encode()+b'\0'+reducer).hexdigest()=='4f3797dc88d49bcff5409a4f968702958e594c96','reducer pin')
    import tempfile
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp); (p/'reducer.mjs').write_bytes(reducer)
        (p/'ledger.jsonl').write_bytes(ledger)
        (p/'check.mjs').write_text('import {replay} from "./reducer.mjs"; import fs from "node:fs"; const jobs=replay(fs.readFileSync(new URL("./ledger.jsonl",import.meta.url),"utf8").trim().split("\\n").map(JSON.parse)); const j=jobs[process.argv[2]]; if (!j || j.state!=="claimed" || j.attempt!==1 || j.consumer!==process.argv[3] || j.request!==process.argv[4] || j.claim!==process.argv[5] || j.revision!=="ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee") throw Error("unclaimed"); console.log("LEDGER_CLAIM_VERIFIED");')
        subprocess.run(['node',str(p/'check.mjs'),job_id,consumer,pin,claim],check=True,timeout=10)
    print('LEDGER_BOUND_REQUEST',job_id,consumer,pin,claim,flush=True)
    return consumer,doc['request'],pin,after,job_id,claim

if __name__=='__main__': main()

"""One-off, fixed public inputs, private E01/E02/E03 candidate-only test.
Run in the existing isolated PCM24 test workflow; no public artifacts or listener.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

BASE = 'https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/'
DIR = 'fm1-practice/knowledge-base/emulator/headless/'
SOURCE = '41eda62baa4f7b57f1fba1c1e15a1501e800a06e'
MANIFEST_COMMIT = 'c5550ec103df698a1514c993b7799c566d6560ed'
MANIFEST_SHA = '11cd12a17bf3ff4c9a5bc012bcacb31e58bb46bbb2c7a90df6be0e46abb3604a'
TESTS = {
    "test_execution_queue.py": "94e89f8b5c8cd8a702c874c2a95342b9abc68f65",
    "test_execution_admission.py": "d8832a1e84272e95112a80fa8d7fc7080eea61a1",
    "test_execution_worker.py": "8d6cf08ba60cc380996f99da2de2a6219eb5f952",
    "test_execution_worker_process.py": "6701227e9a3257ffde98b5493a04be43346397f1",
    "test_convergence.py": "90ee8c79bd3651bca7561089df6512525ef6730b"
}
ENGINE = '48acffcc085ca2bb32108a188ba9de29f519484d81422a6539d9162222794453'
CASES = (
    ('candidate-pcm24-v15', 'v15.fwsc', '088123b1ef1973a52b06c2fb9fb646b9aa532ab3ca5db2b3e6455ee68ef357e4'),
    ('candidate-pcm24-felucca-184', 'felucca.fwsc', '3590cca62ed8c30fbdedc71a0a8dba2909e70cb412f2f3e790228b332196428d'),
)

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def get(ref, name, maximum):
    with urllib.request.urlopen(BASE+ref+'/'+DIR+name, timeout=30) as f:
        need(f.geturl().startswith('https://'), 'non HTTPS')
        raw = f.read(maximum+1)
    need(0 < len(raw) <= maximum, 'file bound')
    return raw

def reject(call, exc=ValueError):
    try:
        call()
    except exc:
        return
    raise RuntimeError('invalid operation accepted')

# Same audited compatible read-only userspace mount adapter as the prior pilot.
BRIDGE = r'''
import runpy, sys
from pathlib import Path
lab, usr = sys.argv[1:3]
sys.argv = [str(Path(lab)/'lab_dispatch.py'), *sys.argv[3:]]
sys.path.insert(0, lab)
import lab_native
original = lab_native.sandbox
def sandbox(work, mounts):
    args = original(work, mounts)
    pos = args.index('--ro-bind')
    if args[pos+1:pos+3] != ['/usr','/usr']:
        raise RuntimeError('mount shape')
    args[pos+1] = usr
    return args
lab_native.sandbox = sandbox
runpy.run_path(sys.argv[0], run_name='__main__')
'''

def run(work, usr):
    need(os.environ.get('GITHUB_ACTIONS') == 'true'
         and os.environ.get('GITHUB_REPOSITORY') == 'josxtm/FM1-USB-MULTIBOOT-'
         and os.environ.get('GITHUB_REF') == 'refs/heads/test/fm1-pcm24-rebuild'
         and os.getuid() > 0, 'test-only host scope')
    root = work/'candidate-service'
    root.mkdir(mode=0o700)
    code = root/'code'; code.mkdir(mode=0o700)
    raw = get(MANIFEST_COMMIT, 'execution-install-pcm24-candidate.json', 65536)
    need(sha(raw) == MANIFEST_SHA, 'manifest external pin')
    manifest = root/'manifest.json'; manifest.write_bytes(raw); manifest.chmod(0o400)
    doc = json.loads(raw)
    need(doc['source_commit'] == SOURCE and len(doc['files']) == 18, 'release inventory')
    for name, info in doc['files'].items():
        need(Path(name).name == name and not name.startswith('.'), 'inventory filename')
        raw = get(SOURCE, name, info['bytes'])
        need(len(raw) == info['bytes'] and sha(raw) == info['sha256'], 'member pin '+name)
        (code/name).write_bytes(raw)
        (code/name).chmod(0o400)
    code.chmod(0o500)
    sys.path.insert(0, str(code))
    import candidate_service as service
    import lab_contract as contract
    from execution_queue import Queue, PIN
    from execution_admission import Admission, Approval, Denied, parse
    from execution_worker import LocalRuntime, run_one
    release = service.CandidateRelease(code, manifest, MANIFEST_SHA, SOURCE)
    need(release.verify_install()['verified_files'] == 18, 'verified inventory')
    original = get('ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee', 'lab_contract.py', 16384)
    need(blob(original) == '54d9d57b041165db19ce379c94ce163bcba85187', 'original registry pin')
    baseline = {'__name__':'historical_contract'}
    exec(compile(original, 'historical_contract', 'exec'), baseline)
    need(len(baseline['PROFILES']) == 9 and all(contract.PROFILES[k] == v
         for k,v in baseline['PROFILES'].items()), 'historical profiles unchanged')
    for name in baseline['PROFILES']:
        req = baseline['example'](name)
        need(contract.plan(req)['request_sha256'] == baseline['plan'](req)['request_sha256'],
             'historical request pin')
    # Original queue, admission, worker and convergence tests run against the exact
    # candidate inventory. No real engine is used by these regression tests.
    testroot = root/'tests'; testroot.mkdir()
    for name, pin in TESTS.items():
        raw = get(SOURCE, name, 65536)
        need(blob(raw) == pin, 'test source pin')
        (testroot/name).write_bytes(raw)
    env = dict(os.environ, PYTHONPATH=str(code), PYTHONDONTWRITEBYTECODE='1')
    for flag in ([], ['-O']):
        subprocess.run([sys.executable,*flag,'-B','-m','unittest','discover','-s',str(testroot),'-v'],
                       cwd=testroot, env=env, check=True, timeout=90)
    print('FM1_CANDIDATE_SERVICE_REGRESSION_PASS', flush=True)
    objects = root/'objects'; objects.mkdir(mode=0o700)
    runs = root/'runs'; runs.mkdir(mode=0o700)
    for pin, name in [(ENGINE, 'candidate'), *[(contract.PROFILES[p]['subject_sha256'], f) for p,f,_ in CASES]]:
        target = objects/pin
        shutil.copyfile(work/'inputs'/name, target)
        need(sha(target.read_bytes()) == pin, 'object pin')
        target.chmod(0o500 if pin == ENGINE else 0o400)
    bridge = root/'bridge.py'; bridge.write_text(BRIDGE); bridge.chmod(0o400)
    class Runtime(LocalRuntime):
        def command(self, args, wasm):
            need(not wasm, 'candidate native only')
            cmd = [sys.executable,'-I','-B',str(bridge),str(code),str(usr),*map(str,args)]
            with tempfile.TemporaryFile(dir=runs) as out, tempfile.TemporaryFile(dir=runs) as err:
                proc = subprocess.Popen(cmd,cwd=code,env={'PATH':'/usr/bin:/bin','LANG':'C','TZ':'UTC'},
                    stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
                try:
                    proc.wait(timeout=120)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL); proc.wait(timeout=5); raise
                out.seek(0)
                data = out.read(1024*1024+1)
                need(len(data)<=1024*1024, 'response bound')
                return proc.returncode,json.loads(data)
    runtime = release.runtime(objects,runs,lambda lab,pin,req:
        (usr/'bin/python3').is_file() and pin==SOURCE, runtime_class=Runtime)
    now = int(time.time())
    consumer = 'lab-owner'
    path = root/'queue.sqlite'
    queue = release.open_queue(path,{consumer})
    peer, client = socket.socketpair()
    audit = []
    envelopes = {}
    approvals = {}
    for i,(name,_,_) in enumerate(CASES):
        req = contract.full_example(name)
        e = dict(request_id='pcm24-'+str(i),attempt=1,lab_commit=SOURCE,expires=now+900,request=req)
        envelopes[name] = e
        approvals[(consumer,e['request_id'],1)] = Approval(parse(contract.canonical(e),expected_pin=SOURCE)[1],now,'approval-'+str(i))
    def gate(records=approvals):
        return Admission(queue,{os.getuid():consumer},records,record_admission=audit.append)
    def authorize(job,req):
        e = next((e for e in envelopes.values() if e['request_id']==job['request_id']),None)
        return bool(e is not None and job['lab_commit']==SOURCE and job['consumer']==consumer
                    and job['attempt']==1 and req==e['request'] and job['expires']==e['expires']
                    and int(time.time())<e['expires'])
    results = {}
    try:
        sample = next(iter(envelopes.values()))
        reject(lambda: parse(contract.canonical(sample)))  # historical pin is not interchangeable
        reject(lambda: Queue(path,contract.plan,{consumer})) # no cross-release reopening
        legacy = Queue(root/'legacy.sqlite',contract.plan,{consumer})
        try:
            reject(lambda: legacy.submit(consumer,dict(sample,lab_commit=PIN),now=now))
        finally:
            legacy.close()
        bad = dict(sample,request_id='bad',request=contract.full_example('native-pcm24-v15'))
        record = Approval(parse(contract.canonical(bad),expected_pin=SOURCE)[1],now,'negative')
        reject(lambda: gate({(consumer,'bad',1):record}).submit(peer,contract.canonical(bad)),Denied)
        reject(lambda: gate({}).submit(peer,contract.canonical(sample)),Denied)
        need(not runtime.preflight(code,PIN,sample['request']), 'legacy runtime pin accepted')
        for name,_,expected in CASES:
            e = envelopes[name]; raw = contract.canonical(e)
            need(gate().submit(peer,raw)['state']=='pending','admission')
            need(gate().submit(peer,raw)['state']=='pending','duplicate')
            need(run_one(queue,runtime,authorize)=='verified','actual candidate worker '+name)
            state = gate().status(peer,e['request_id'],1)
            need(state['receipt_sha256']==expected,'historical candidate receipt parity '+name)
            need(gate().submit(peer,raw)['state']=='verified','terminal duplicate')
            candidates = [p for p in runs.iterdir() if (p/'receipt.sha256').is_file()
                          and (p/'receipt.sha256').read_text().strip()==expected]
            need(len(candidates)==1,'unique verified run')
            capture = candidates[0]/'capture'/'receipt.json'
            rec = json.loads(capture.read_bytes())
            need(sha(capture.read_bytes())==expected and rec['isolation']=={
                'external_route':False,'interfaces':['lo'],'loopback':True,
                'main_routes':0,'network_changed':True,'readonly_inputs':True},'receipt and isolation')
            need(set(rec['capabilities'])==set(e['request']['capabilities'])
                 and all(v['status']=='CAPTURE_VERIFIED' for v in rec['capabilities'].values()),'capability coverage')
            results[name]={'receipt_sha256':expected,'request_sha256':rec['request_sha256'],
                'capabilities':{k:v['status'] for k,v in rec['capabilities'].items()},
                'isolation':rec['isolation'],'queue_state':'verified'}
            queue.close(); queue=release.open_queue(path,{consumer})
            need(gate().status(peer,e['request_id'],1)==state,'durable local queue reopen')
        need(run_one(queue,runtime,authorize) is None,'unexpected replay')
        need(queue.db.execute('SELECT count(*) FROM jobs').fetchone()[0]==2,'queue count')
        print('FM1_PCM24_SERVICE_ACCEPTANCE',json.dumps({'status':'PASS_PRIVATE_CANDIDATE_LAB',
            'runtime_commit':SOURCE,'verified_files':18,'historical_profiles_unchanged':9,
            'real_runs':2,'results':results,'duplicate':'NO_NEW_CLAIM','queue_reopen':'PASS',
            'cross_release':'REJECTED','public_admission':'UNCHANGED','deployment':'NOT_EXECUTED'},sort_keys=True),flush=True)
    finally:
        peer.close(); client.close(); queue.close()

if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())

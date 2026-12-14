"""Fixed PCM24 candidate-only acceptance using the original contract and dispatcher.
Run only from the branch-scoped test workflow on trusted single-user Linux.
No public captures, arbitrary inputs, or production profile admission.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.request

BASE = 'https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/'
DIR = 'fm1-practice/knowledge-base/emulator/headless/'
ORIGINAL = 'ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee'
VARIANT = 'd3c1767b53ce0b4d0e7df7d48e775617cc7e2528'
MANIFEST = '8ddaec49ab615c72578ae74770f0e79f5d1acab1'
CANDIDATE = '48acffcc085ca2bb32108a188ba9de29f519484d81422a6539d9162222794453'
ORIG_PCM24 = '2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283'
FILES = {
    'lab_contract.py': '877b2801b70592838b02fe06274826239dd9ec88',
    'lab_native.py': '90232bdd7a5a5d36c35379de1337cfa54a8ec098',
    'lab_dispatch.py': '0e5d9d0c64d3202a7f5e94ca81e9596350430557',
}
def need(ok, msg):
    if not ok: raise RuntimeError(msg)

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def get(url, maximum, pin=None):
    with urllib.request.urlopen(url,timeout=30) as f:
        need(f.geturl().startswith('https://'), 'non-HTTPS response')
        raw=f.read(maximum+1)
    need(0<len(raw)<=maximum,'input size')
    if pin: need(sha(raw)==pin,'input SHA mismatch')
    return raw

def run(work, usr):
    root=work/'candidate-contract'
    root.mkdir(mode=0o700)
    code=root/'code'; code.mkdir(mode=0o700)
    raw=get(BASE+MANIFEST+'/'+DIR+'execution-install-manifest.json',65536,
        'f7a5f3ada5712587304954dc01d2917a929e4e85812127f9bd6ed0f977fae46c')
    doc=json.loads(raw)
    need(doc['source_commit']=='c86e7376dcfc55b1f08a5616231648d2db8c4be0','manifest source')
    need(len(doc['files'])==16,'inventory')
    for name,item in doc['files'].items():
        need(Path(name).name==name and name not in {'.','..'},'filename')
        data=get(BASE+doc['source_commit']+'/'+DIR+name,item['bytes'],item['sha256'])
        need(len(data)==item['bytes'],'size')
        (code/name).write_bytes(data)
    original=code/'lab_contract.py'
    original_raw=original.read_bytes()
    need(blob(original_raw)=='54d9d57b041165db19ce379c94ce163bcba85187','original contract')
    baseline={}
    exec(compile(original_raw,str(original),'exec'),baseline)
    for name,pin in FILES.items():
        data=get(BASE+VARIANT+'/'+DIR+name,131072)
        need(blob(data)==pin,'candidate code blob')
        (code/name).write_bytes(data)
    # Identical sandbox-only loopback verifier as the successful PCM parity run.
    data=get(BASE+'389acf74e7f5a91d4d31075f1b719ab3b2fbdea1/'+DIR+'netguard_bwrap_probe.py',16384)
    need(blob(data)=='a310f7c015eb083a31d24611efc0c20d96a478c3','netguard pin')
    (code/'netguard.py').write_bytes(data)
    sys.path.insert(0,str(code))
    import lab_contract as contract
    import lab_native,lab_dispatch
    need(len(baseline['PROFILES'])==9 and len(contract.PROFILES)==11,'profile count')
    need(all(contract.PROFILES[k]==v for k,v in baseline['PROFILES'].items()),'historical profile changed')
    need(contract.PCM24==ORIG_PCM24 and contract.PCM24_CANDIDATE==CANDIDATE,'engine pins')
    def rejected(q):
        try: contract.plan(q)
        except ValueError: return
        raise RuntimeError('invalid profile identity accepted')
    def alter(q,**kw): return dict(q,**kw)
    cases=[('candidate-pcm24-v15','native-pcm24-v15','v15.fwsc'),
           ('candidate-pcm24-felucca-184','native-pcm24-felucca-184','felucca.fwsc')]
    original_sandbox=lab_native.sandbox
    def sandbox(directory,mounts):
        args=original_sandbox(directory,mounts)
        pos=args.index('--ro-bind')
        need(args[pos+1:pos+3]==['/usr','/usr'],'unexpected original mount')
        args[pos+1]=str(usr)
        return args
    lab_native.sandbox=sandbox
    candidate=work/'inputs/candidate'
    need(sha(candidate.read_bytes())==CANDIDATE,'candidate identity')
    results={}
    for name,old,fw in cases:
        q=contract.full_example(name)
        oldq=baseline['full_example'](old)
        need(q['capabilities']==oldq['capabilities'] and q['events']==oldq['events'],'scenario changed')
        need(contract.plan(oldq)['request_sha256']==baseline['plan'](oldq)['request_sha256'],'old request digest')
        for bad in (alter(q,engine_sha256=ORIG_PCM24),alter(oldq,engine_sha256=CANDIDATE),alter(q,profile=old),alter(q,engine_sha256='0'*64)):
            rejected(bad)
        need(contract.plan(q)['status']=='PLANNED_NOT_EXECUTED','planning semantics')
        need(lab_dispatch.dispatch(q,root/'untrusted')['status']=='NOT_EXECUTED','untrusted dispatch')
        profile_results=[]
        for i in (1,2):
            target=root/(name+'-'+str(i))
            request=root/(name+'-'+str(i)+'.json')
            request.write_bytes(contract.canonical(q))
            receipt=lab_dispatch.dispatch(q,target,candidate,work/'inputs'/fw,trusted_lab=True)
            need(receipt['status']=='CAPTURE_VERIFIED','dispatch '+name+': '+str(receipt.get('reason')))
            need(set(receipt['capabilities'])==set(q['capabilities']) and all(v['status']=='CAPTURE_VERIFIED' for v in receipt['capabilities'].values()),'capability coverage')
            need(receipt['isolation']==lab_dispatch.ISOLATION,'isolation')
            checked=subprocess.run([sys.executable,'-I','-B','-c',
                'import sys,runpy; sys.path.insert(0,sys.argv[1]); sys.argv=[sys.argv[1]+"/lab_dispatch.py",*sys.argv[2:]]; runpy.run_path(sys.argv[0],run_name="__main__")',
                str(code),str(request),'--root',str(target),'--verify-only'],capture_output=True,check=True,timeout=40)
            need(json.loads(checked.stdout)==receipt,'independent reread')
            summary={'request_sha256':receipt['request_sha256'],'receipt_sha256':sha((target/'receipt.json').read_bytes()),
                'caps':{k:v['status'] for k,v in receipt['capabilities'].items()},
                'artifact_hashes':{k:v['artifact']['sha256'] for k,v in receipt['capabilities'].items() if 'artifact' in v},
                'isolation':receipt['isolation']}
            profile_results.append(summary)
        need(profile_results[0]==profile_results[1],'nondeterministic candidate receipt')
        results[name]=profile_results[0]
        print('FM1_PCM24_CONTRACT_PROFILE',name,json.dumps(profile_results[0],sort_keys=True),flush=True)
    print('FM1_PCM24_CONTRACT_ACCEPTANCE',json.dumps({'status':'PASS_CANDIDATE_ONLY','historical_profiles_unchanged':9,'new_profiles':2,'runs':4,'results':results},sort_keys=True),flush=True)
if __name__=='__main__': run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())

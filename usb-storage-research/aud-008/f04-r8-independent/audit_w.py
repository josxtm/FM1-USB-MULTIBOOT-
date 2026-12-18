"""Independent AUD-008 controls; exact R8 sources unmodified."""
import base64, errno, hashlib, json, os, struct, subprocess, sys, tempfile
from pathlib import Path
from unittest.mock import patch

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'aud008-r8-exact'),str(here.parent/'aud008')]
from group_journal import Journal, Invalid, LIMIT
from supervisor import Supervisor
from bot_write import CBW, CSW
from verify_vectors import read_view

refs=here.parent/'aud008'
v=json.loads((refs/'sectors.json').read_text())
ap=refs/'refs'/'AUD005-A.img'
bp=refs/'refs'/'AUD005-B.img'
def sha(b): return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x: raise RuntimeError(msg)
def synthetic_read(p,pin):
    with p.open('rb') as f: b=f.read()
    need(len(b)==34603008 and sha(b)==pin,'base pin')
    return b
A=synthetic_read(ap,v['base_sha256'])
HA=v['base_sha256']
HC=v['expected_committed_view_sha256']
C=[(r['lba'],base64.b64decode(r['after_base64'],validate=True)) for r in v['commands']]
for r,(l,b) in zip(v['commands'],C,strict=True):
    need(sha(A[512*l:512*l+512])==r['before_sha256'] and sha(b)==r['after_sha256'],'sector pin')
def validate(img): read_view(img,v)
def setup(p,base=A,validation=validate):
    j=Journal(p,base,create=True); return j,Supervisor(j,validation,enabled=True)
def rejection(fn,types=(Invalid,),why=None):
    try: fn()
    except types as e:
        if why is not None: need(str(e)==why,'unexpected rejection: '+str(e))
        return
    raise RuntimeError('accepted unexpectedly')
def cmd(s,g,l,b,tag=17,stop=None):
    cdb=struct.pack('>BBIBHB',42,0,l,0,1,0)
    s.transfer(g,'cbw',CBW.pack(b'USBC',tag,512,0,0,10,cdb.ljust(16,b'\0')))
    for off in range(0,512,64):
        if stop==off: return
        s.transfer(g,'out',b[off:off+64])
    if stop==512: return
    need(CSW.unpack(s.transfer(g,'csw'))==(b'USBS',tag,0,0),'CSW')
def group(s,g,changes=C):
    for l,b in changes: cmd(s,g,l,b)
def run(*a,code=0):
    proc=subprocess.run([sys.executable,__file__,*map(str,a)],capture_output=True,text=True,timeout=35)
    need(proc.returncode==code, f'{a[0]} rc={proc.returncode} {proc.stderr}')
    if code==73: need(proc.stdout.strip()==('boundary '+str(a[-1])+' opt='+str(sys.flags.optimize)),proc.stdout)
    return proc.stdout.strip()
def reopen(p,expected):
    need(run('read',p)==f'{expected} opt={sys.flags.optimize}','reopen full hash')
def baseline(j,p):
    need(sha(j.image)==HA and j.log.stat().st_size==0,'premature publication')
    reopen(p,HA)
def temp(): return tempfile.TemporaryDirectory(prefix='aud008-w-')
def marker(p,action):
    with temp() as d:
        q=Path(d)/'copy'
        import shutil
        shutil.copytree(p,q)
        action(q)
        need(run('read',q,code=2).startswith('REJECTED'),'reopen must reject')
def main():
    report={}
    with temp() as d:
        p=Path(d)/'j'; j,s=setup(p); g=s.begin()
        for i,(l,b) in enumerate(C,1):
            cmd(s,g,l,b)
            if i in (1,13,14): baseline(j,p)
        s.publish(g); reopen(p,HC); need(sha(j.image)==HC and j.seq==14,'commit')
        report['W01']='PASS CSW1/13/14=A; after publish=C'
    with temp() as d:
        p=Path(d)/'j'; j,s=setup(p); g=s.begin(); group(s,g,C[::-1]); s.publish(g)
        reopen(p,HC); rejection(lambda:s.publish(g)); need(j.seq==14 and j.log.stat().st_size==7840,'duplicate')
        report['W02']='PASS reversed order; stale repeated publish; log=7840'
    for mode in ('omit','coherent'):
        for index in range(2):
            c=dict(C)
            if mode=='omit':
                why=('FAT2','FSInfo')[index]; del c[v['negative_overlays'][index]['omit_lba']]
            elif index==0:
                why='free/hint'
                for l in (1,7):
                    b=bytearray(c[l]); struct.pack_into('<I',b,488,struct.unpack_from('<I',b,488)[0]-1); c[l]=bytes(b)
            else:
                why='chain'
                for l in (1072,):
                    b=bytearray(c[l]); struct.pack_into('<I',b,64+28,512); c[l]=bytes(b)
            with temp() as d:
                p=Path(d)/'j'; j,s=setup(p); g=s.begin(); group(s,g,c.items())
                rejection(lambda:s.publish(g),(ValueError,),why); baseline(j,p)
    report['W03']='PASS FAT2 and backup FSInfo negatives; no durable change'
    report['W04']='PASS equal bad FSInfo, and matching FATs with wrong file size; no durable change'
    with temp() as d:
        p=Path(d)/'j'; j,s=setup(p); g=s.begin(); group(s,g); s.publish(g); reopen(p,HC)
        need(run('wrongbase',p,code=2)=='REJECTED marker identity','wrong base reason')
        need(sha(ap.read_bytes())==HA,'original')
    report['W05']='PASS file read only, immutable bytes; same-capacity B rejected by marker identity'
    for operation in ('reset','detach'):
        for condition in (0,1,2):
            with temp() as d:
                p=Path(d)/'j'; j,s=setup(p); g=s.begin()
                if condition==0: cmd(s,g,*C[0],stop=512)
                if condition==1: cmd(s,g,*C[0]); cmd(s,g,*C[1],stop=128)
                if condition==2: group(s,g)
                getattr(s,operation)()
                baseline(j,p); h=s.begin()
                rejection(lambda:s.transfer(g,'csw')); rejection(lambda:s.publish(g))
                cmd(s,h,*C[0],tag=17); group(s,h,C[1:]); s.publish(h); reopen(p,HC)
        report['W06' if operation=='reset' else 'W07']='PASS 3 boundaries; stale generation and same-tag reuse; fresh complete commit'
    for action in ('reset','detach'):
        with temp() as d:
            p=Path(d)/'j'; setup(p);run('writer',p,'no_client_ack_'+action,code=73);reopen(p,HC)
    report['W08']='PASS reset/detach then process exit after publish before client ACK; C'
    observed=[]
    for stage,exp in (('partial_append',HA),('log_synced',HA),('marker_synced',HA),('marker_replaced',HC),('directory_synced',HC)):
        with temp() as d:
            p=Path(d)/'j';setup(p);run('writer',p,stage,code=73);reopen(p,exp);observed.append(stage+'='+('A' if exp==HA else 'C'))
    report['W09']='PASS process exit; '+', '.join(observed)
    with temp() as d:
        p=Path(d)/'j';j,s=setup(p);g=s.begin();group(s,g);s.publish(g)
        committed=j.log.read_bytes()
        for n in (1,400):
            j.log.write_bytes(committed+b'R'*n);reopen(p,HC);need(j.log.read_bytes()==committed,'uncommitted tail')
        for file in ('committed','blocks.log'):
            marker(p,lambda q:(q/file).write_bytes((q/file).read_bytes()[:-1]))
        marker(p,lambda q:(q/'committed').unlink())
        marker(p,lambda q:(q/'blocks.log').write_bytes(bytes([(q/'blocks.log').read_bytes()[0]^1])+(q/'blocks.log').read_bytes()[1:]))
    report['W10']='PASS 2 tails recovered; short/missing marker and truncated/corrupt committed prefix rejected'
    with temp() as d:
        p=Path(d)/'j';base=bytes(64*512);j,s=setup(p,base,lambda _:None)
        g=s.begin()
        for i in range(31): cmd(s,g,i,b'B'*512)
        need(len(s.tx.stage.pending)==31,'31')
        cmd(s,g,31,b'B'*512);need(len(s.tx.stage.pending)==32,'32')
        for i in range(64): cmd(s,g,31,bytes([i])*512)
        need(len(s.tx.stage.pending)==32,'overwrite does not allocate another sector')
        rejection(lambda:cmd(s,g,32,b'B'*512),why='stage capacity')
        need(s.tx is None and j.log.stat().st_size==0,'33 must abort before disk')
        for _ in range(58):
            g=s.begin();group(s,g,[(i,b'X'*512) for i in range(32)]);s.publish(g)
        g=s.begin();group(s,g,[(i,b'Y'*512) for i in range(16)]);s.publish(g)
        before=j.log.stat().st_size;need(before==1048320 and before<LIMIT,'near cap')
        g=s.begin();cmd(s,g,0,b'Z'*512);rejection(lambda:s.publish(g),why='journal full')
        need(j.log.stat().st_size==before and sha(Journal(p,base).image)==sha(j.image),'unchanged at cap')
    report['W11']='PARTIAL 31/32 accepted staging; 33 abort; repeated LBA bounded; 1048320 B then journal-full, no disk growth; no count limit demonstrated'
    for part in ('log','marker'):
        with temp() as d:
            p=Path(d)/'j';j,s=setup(p);g=s.begin();group(s,g)
            old=Path.open
            def inject(path,*args,**kwargs):
                mode=args[0] if args else kwargs.get('mode','r')
                if (part=='log' and path==j.log and mode=='ab') or (part=='marker' and path==j.tmp and mode=='xb'):
                    raise OSError(errno.ENOSPC,'synthetic ENOSPC')
                return old(path,*args,**kwargs)
            with patch.object(Path,'open',inject):
                rejection(lambda:s.publish(g),(OSError,))
            stale=lambda:s.publish(g)
            rejection(stale);reopen(p,HA)
            need(j.log.stat().st_size==0,'uncommitted tail')
    report['W12']='PARTIAL injected ENOSPC at append/temporary marker open, fresh process A; no actual FS quota'
    with temp() as d:
        p=Path(d)/'j';j,s=setup(p)
        rejection(lambda:Supervisor(j,validate).begin(),why='disabled or busy')
        g=s.begin();rejection(s.begin,why='disabled or busy')
        rejection(lambda:s.transfer(g,'unsupported'),why='unsupported operation');baseline(j,p)
    report['W13']='PARTIAL default OFF, same-Supervisor busy and invalid sequence; no cross-process exclusion proof'
    need(sha(ap.read_bytes())==HA,'final base hash')
    print(json.dumps(report,indent=2))
def boundary(p,when):
    j=Journal(p,A);s=Supervisor(j,validate,enabled=True);g=s.begin();group(s,g)
    orig=j.commit
    def leave():
        print('boundary '+when+' opt='+str(sys.flags.optimize),flush=True);os._exit(73)
    def commit(*a,**kw):
        if when=='partial_append':
            return orig(*a,**kw,cut=200,crash=lambda at: leave() if at=='log_synced' else None)
        return orig(*a,**kw,crash=lambda at:leave() if at==when else None)
    if not when.startswith('no_client_ack_'): j.commit=commit
    s.publish(g)
    if when.startswith('no_client_ack_'):
        getattr(s,when.removeprefix('no_client_ack_'))()
        leave()
    raise RuntimeError('boundary not reached')
if __name__=='__main__':
    if len(sys.argv)==1: main()
    else:
        mode, p=sys.argv[1:3]
        if mode=='writer': boundary(Path(p),sys.argv[3])
        else:
            try:
                j=Journal(p,A if mode=='read' else synthetic_read(bp,v['donor_sha256']))
                h=sha(j.image)
                if h==HC: validate(j.image)
                print(f'{h} opt={sys.flags.optimize}')
            except (Invalid,FileNotFoundError) as e:
                print('REJECTED '+(str(e) if isinstance(e,Invalid) else 'missing marker'));sys.exit(2)

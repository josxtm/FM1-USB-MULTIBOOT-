import io,json,tempfile,pathlib,copy
import studio_melodee_atlas as a
results=[]
def check(n,c):
 if not c:raise RuntimeError(n)
 results.append(n)
def rejects(n,f):
 try:f()
 except (RuntimeError,FileExistsError):results.append(n);return
 raise RuntimeError('accepted '+n)
for k in 'DEF':
 p=a.plan(k);check(k+' bounds',len(p['events'])<=64 and len(p['marks'])<=16 and p['duration_ms']<=10000);check(k+' pins',p['engine_sha256']==a.ENGINE and p['subject_sha256']==a.FW);check(k+' marks',all(m['frame_nominal_ms']>m['event_at_ms'] for m in p['marks']))
rejects('unknown route',lambda:a.plan('other'));original=copy.deepcopy(a.ROUTES['D'])
for name,route in [('oversize duration',(10016,original[1])),('invalid token',(9600,[(2800,'x','m903c64',1)])),('play forbidden',(9600,[(2800,'x','PLAY',80)])),('unexpected confirm',(9600,[(2800,'x','OCTUP',80)])),('unexpected engine select',(9600,[(2800,'x','e5',1)])),('save long forbidden',(9600,[(2800,'x','SAVE',700)])),('encoder outside allowed',(9600,[(2800,'x','e2',1)])),('encoder too large',(9600,[(2800,'x','e1',4)])),('invalid order',(9600,[(3200,'x','HOME',80),(3100,'y','HOME',80)])),('duplicate marks',(9600,[(2800,'x','HOME',80),(3200,'x','HOME',80)])),('outside mark',(9600,[(9500,'x','HOME',80)])),('over marks',(9600,[(2800+i*300,f'x{i}','HOME',80) for i in range(17)]))]:
 a.ROUTES['D']=route;rejects(name,lambda:a.plan('D'))
a.ROUTES['D']=original
# Synthetic uniform byte arrays are only parser fixtures and never included in the visual guide.
f1=a.HEADER+b'\x11'*172800;f2=a.HEADER+b'\x22'*172800;p={'expected_frames':2,'marks':[{'frame':0,'label':'a'},{'frame':1,'label':'b'}]}
with tempfile.TemporaryDirectory() as d:
 root=pathlib.Path(d);out=root/'ok';out.mkdir();r=a.stream_collect(io.BytesIO(f1+f2),p,out);check('fixture frame extraction',r['frames']==2 and (out/'a.ppm').read_bytes()==f1 and (out/'b.ppm').read_bytes()==f2);check('fixture stream digest',r['stream_sha256']==a.sha(f1+f2));rejects('exclusive no overwrite',lambda:a.stream_collect(io.BytesIO(f1+f2),p,out))
 for n,raw in [('truncated',f1+f2[:-1]),('bad header',b'X'+f1[1:]+f2),('frame overflow',f1+f2+f2),('missing mark',f1)]:
  out=root/n;out.mkdir();rejects(n,lambda:a.stream_collect(io.BytesIO(raw),p,out))
print(json.dumps({'count':len(results),'checks':results,'routes':{k:a.plan(k) for k in a.ROUTES}},sort_keys=True,indent=2))

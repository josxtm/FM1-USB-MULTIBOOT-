from pathlib import Path
import hashlib
p=Path('/tmp/l6-init020/mix_probe.py');s=p.read_text()
if hashlib.sha256(s.encode()).hexdigest()!='f63bfb3dd2201d877e12900d036402185578940fe7ea50c2dd5cc49e8ae6495d':raise ValueError('runner pin')
s=s.replace("out=base/'mix'; out.mkdir(mode=0o700)","out=P('/tmp/l6-init021/record'); out.mkdir(mode=0o700)\nfrom sdcard import create, files, wav\ncard=out/'card.img';create(card)\nrefs={}")
s=s.replace(" for ch,name in [(3,'note48'),(4,'note67')]:", " td=P('/tmp/l6-init021/td3.s16le');raw=td.read_bytes();need(sha(raw)=='5e2816a9b95ef9612ec817a2b1ea0e9a9f92480052131b1c962d8be650ea59e2','TD3 pin');pins[str(td)]=sha(raw);y=np.repeat(np.frombuffer(raw,'<i2').astype(float)[:,None]/32768*.01,2,axis=1).astype('<f4');refs[1]=y.astype(float);(audio/'channel-1.f32').write_bytes(y.tobytes())\n for ch,name in [(3,'note48'),(4,'note67')]:")
s=s.replace("need(sha(raw)==report['captures'][name]['sha256'],'source hash')","need(sha(raw)==report['captures'][name]['sha256']=={'note48':'8f414c967dcf2759fbc39a2a946e09fc1d0eb1f49c155cb49ee39f4ab505b84a','note67':'573d292dc3af00c89e61661f81b8599c81950ff7501d7d381fcd3d46c384dedd'}[name],'source hash')")
s=s.replace("(audio/f'channel-{ch}.f32').write_bytes(y.astype('<f4').tobytes())","(audio/f'channel-{ch}.f32').write_bytes(y.astype('<f4').tobytes());refs[ch]=y.astype('<f4').astype(float)")
s=s.replace("deadline=time.monotonic()+70","deadline=time.monotonic()+95")
s=s.replace("   with (out/f'guest-{i}.log')", "   if i==0:args+=['-drive',f'if=sd,format=raw,id=l6-sd,file={card}']\n   with (out/f'guest-{i}.log')")
a=s.index('  wait(lambda:clocks[0]>=4000');z=s.index('  for i in (0,1):cmd(i,\'stop\')',a)
s=s[:a]+"  wait(lambda:clocks[0]>=4000 and bool(rows[4]&256));gw(1500);send(0,6,4,700)\n  for ch in (1,3,4):send(1,4,ch-1,-30);gw(300)\n  send(0,8,1,0);gw(1500);print('starting record',clocks,flush=True);send(1,3,24,1,100);gw(5000);print('stopping record',clocks,flush=True);send(1,3,24,1,100);gw(2500);send(0,8,0,0);gw(500)\n"+s[z:]
a=s.index('  m=measurements');z=s.index('\n finally:',a)
s=s[:a]+'''  rec=files(card);print('REC FILES',list(rec),flush=True);need(len(rec)==7,'seven recorder WAVs expected')
  records={};signals={}
  for name,raw in rec.items():
   x=wav(raw);key=name.split('/')[-1];signals[key]=x;records[key]={'frames':len(x),'lanes':x.shape[1],'sha256':sha(raw),'rms':np.sqrt(np.mean(x*x,axis=0)).tolist(),'peak':np.max(np.abs(x),axis=0).tolist()};print(key,records[key],flush=True)
   (out/key).write_bytes(raw)
  need(len(set(v['frames'] for v in records.values()))==1,'unequal recording lengths')
  need(all(max(v['peak'])<.95 for v in records.values()),'clip')
  def score(x,y):
   n=len(y);k=len(x)//n;need(k>=2,'record too short')
   a=x[:k*n].reshape(k,n).mean(axis=0);a-=a.mean();b=y-y.mean();return float(np.max(np.abs(np.fft.ifft(np.fft.fft(a)*np.conj(np.fft.fft(b)))))/max(1e-20,np.linalg.norm(a)*np.linalg.norm(b)))
  corr={}
  for ch in (1,3,4):
   key=next(k for k in signals if k.startswith(f'TRACK{ch:02d}'));x=signals[key];y=refs[ch];corr[key]=[score(x[:,i],y[:,i]) for i in range(x.shape[1])];print('CORRELATION',key,corr[key],flush=True)
   need(min(corr[key])>.85,'source waveform mismatch '+key)
  for ch in (2,5,6):
   key=next(k for k in signals if k.startswith(f'TRACK{ch:02d}'));need(max(records[key]['rms'])<1e-7,'inactive input not silent '+key)
  master=next(k for k in signals if k.startswith('MASTER'));need(min(records[master]['rms'])>1e-4,'missing master')
  res={'status':'THREE_SOURCE_SD_PASS','records':records,'correlations':corr,'acknowledged_commands':seq,'guest_exits':exits,'source_sha256':list(pins.values()),'source_kind':['historical TD3 excerpt','Felucca HOST_WASM note48','Felucca HOST_WASM note67'],'native_fwsc':False,'real_time':False};(out/'result.json').write_text(json.dumps(res,indent=2)+'\\n');print(json.dumps(res),flush=True)'''+s[z:]
Path('/tmp/l6-init021/record_probe.py').write_text(s)

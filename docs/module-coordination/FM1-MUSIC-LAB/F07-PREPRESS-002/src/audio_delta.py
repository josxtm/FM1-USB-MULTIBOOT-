"""F07-002: deterministic original educational renders only, no third-party music.
Run only this module; audio_lab.py is the unchanged F06 synthesis library, not its main.
Each file groups only pedagogically related comparisons; exact sample ranges and events
are saved to the manifest. No use of copyrighted recordings, external samples, or FM1 claims.
"""
import audio_lab as al
from audio_lab import FS,PPQN,BPM,GAINS,PAN,PATCHES,stereo,note,env,wave,fade,norm,delay,drum,ticksec,save,h,rms
import numpy as np, scipy.signal as sig, scipy.io.wavfile as wav, json, hashlib, subprocess, math
from pathlib import Path
from copy import deepcopy
R=Path(__file__).resolve().parents[1]
P=json.load(open(R/'inputs/project.json'))
OLD={x['id']:x for x in json.load(open(R/'inputs/audio-manifest.json')) if not x['id'].startswith('AU-P2-')}
A= al.manifest
ledger={}
def e(role,st,n,gate=120,v=70,b=1,shift=0,accent=False):
 return dict(role=role,note_midi=n,onset_ticks=(b-1)*3840+(st-1)*240+shift,duration_ticks=gate,velocity=v,bar=b,step=st,accent=accent)
def project(start,bars,roles=None):
 return [dict(x,onset_ticks=x['onset_ticks']-(start-1)*3840,bar=x['bar']-start+1) for x in P['events'] if start<=x['bar']<start+bars and (roles is None or x['role'] in roles)]
def change(z,fn,**kw):return [dict(x,**kw) if fn(x) else dict(x) for x in z]
def part(label,x,meta):return (label,x if x.ndim==2 else stereo(x),meta)
def evt(z, bars=1,bpm=126, patch=None,gain=None,pan=None,wet=False,automation=None,tail=1.2):
 patches=deepcopy(PATCHES); 
 for role,p in (patch or {}).items():patches.setdefault(role,{}).update(p)
 gains={**GAINS,**(gain or {})};pans={**PAN,**(pan or {})}
 n=round((ticksec(bars*3840,bpm)+tail)*FS);stems={}
 for x in z:
  role=x['role'];i=round(ticksec(x['onset_ticks'],bpm)*FS);d=ticksec(x['duration_ticks'],bpm)
  if role in GAINS and role in ('kick','clap','hat','openhat'):
   # fixed noise per role/onset, independent of order, velocity and gate
   seed=int.from_bytes(hashlib.sha256(f"F07-002:{role}:{x['onset_ticks']}".encode()).digest()[:8],'little')
   al.rng=np.random.default_rng(seed);v=drum(role)
  else:
   p=patches[role].copy()
   if automation and role==automation['role']:
    # oscillator and envelope unchanged; time-dependent one-pole filter, continuous global lane sampled at audio rate.
    q=note(x['note_midi'],d,**dict(p,cut=0,depth=0));envv=env(d,p['a'],p['de'],p['s'],p['rel'])
    # note(cut=0) already applies envelope; recover oscillator only where envelope nonzero, to apply filter before VCA.
    raw=np.divide(q,envv,out=np.zeros_like(q),where=envv>1e-12)
    ts=(i+np.arange(len(q)))/FS/(ticksec(3840,bpm))
    cuts=np.interp(ts,automation['bars'],automation['hz'])
    aa=1-np.exp(-2*np.pi*cuts/FS);y=np.empty_like(raw);pr=0.
    for j in range(len(raw)):pr+=aa[j]*(raw[j]-pr);y[j]=pr
    v=y*envv
   else:v=note(x['note_midi'],d,**p)
  s=stems.setdefault(role,np.zeros((n,2)))
  al.add(s,v,i/FS,gains[role]*x['velocity']/127*(1.12 if x.get('accent') else 1),pans[role])
 if wet:
  for role in ('lead','arp'):
   if role in stems:stems[role]=delay(stems[role],357.143,.28,.18)
 bus=sum(stems.values(),np.zeros((n,2)))
 return bus,dict(bpm=bpm,ppqn=960,bars=bars,events=z,patches={r:patches[r] for r in stems if r in patches},gains_linear={r:gains[r] for r in stems},pan={r:pans[r] for r in stems},wet=wet,automation=automation,tail_s=tail,noise_seed='SHA256(F07-002:role:onset_ticks) first 8 LE',stem_roles=list(stems))
def ep(label,z,*args,**kwargs):
 x,m=evt(z,*args,**kwargs);return part(label,x,m)
def sp(label,x,**meta):return part(label,x,meta)
def emit(id,title,lessons,parts,constant,variable,limits='Modelo matemático universal; no firmware ni valoración perceptiva.'):
 assert id not in OLD and id not in ledger
 arr=[];segments=[];start=0;gap=round(.3*FS)
 for i,(label,x,m) in enumerate(parts):
  assert len(x)>0 and x.shape[1]==2 and np.isfinite(x).all()
  if i:arr.append(np.zeros((gap,2)));start+=gap
  arr.append(x);segments.append(dict(label=label,start_frame=start,end_frame=start+len(x),start_s=start/FS,end_s=(start+len(x))/FS,metadata=m,unscaled_rms=float(rms(x)),unscaled_peak=float(abs(x).max())));start+=len(x)
 y=np.concatenate(arr)
 rec=dict(lesson_ids=lessons,segments=segments,constants=constant,variables=variable,limits=limits,fs=FS,gap_frames=gap,renderer='F06 synthesis library + explicit F07 delta',source_project_sha256=h(R/'inputs/project.json'))
 m=save(id,y,title,rec,'prepress_delta')
 ledger[id]=m
 return m
def tone(n,d=.6,role='pad',**kw):return note(n,d,**dict(PATCHES[role],**kw))
def tom(n,d=.5,**kw):return note(n,d,**dict(kind='triangle',cut=1800,a=.008,de=.08,s=.65,rel=.1,**kw))
def scale(ns):return al.cat([tom(n,.25)*.25 for n in ns],.06)
def getold(id):return OLD[id]['recipe']
def basecommon(id,role='pad'):
 return [dict(x,role=x.get('role',role),bar=x['onset_ticks']//3840+1,step=(x['onset_ticks']%3840)//240+1,accent=x.get('accent',False)) for x in getold(id)['midi_events']]
# C03 two independent exercises
z=basecommon('AU-C03-A');v=change(z,lambda x:x['role']=='hat' and x['step']==7,velocity=50)
p=basecommon('AU-C03-B','pad');q=change(p,lambda x:x['note_midi']==60,duration_ticks=480)
commonpatch={'pad':dict(kind='triangle',cut=1800,a=.008,de=.08,s=.65,rel=.1)}
emit('AU-P2-GRID','Rejilla: velocity y gate',['C03'],[ep('A percusión',z,bpm=120),ep('B hat paso 7 V50',v,bpm=120),ep('C piano base',p,bpm=120,patch=commonpatch),ep('D Do4 gate480',q,bpm=120,patch=commonpatch)],'120 BPM, posiciones y resto de eventos iguales dentro de cada pareja','A/B velocity; C/D gate; no comparar globalmente A/C.')
scale_minor=[0,2,3,5,7,8,10,12];scale_major=[0,2,4,5,7,9,11,12]
emit('AU-P2-SCALES','Escalas e intervalo de quinta',['C04','G06-01'],[sp('C mayor',scale([60+x for x in scale_major]),notes=[60+x for x in scale_major]),sp('C menor',scale([60+x for x in scale_minor]),notes=[60+x for x in scale_minor]),sp('D menor',scale([62+x for x in scale_minor]),notes=[62+x for x in scale_minor]),sp('G3 a D4',scale([55,62]),notes=[55,62])],'onda triangular, gate0,25 s, separación 0,06 s','clase de escala, raíz y quinta')
emit('AU-P2-AM','A menor y su primera inversión',['C05'],[ep('A · A3 C4 E4',[e('pad',1,k,3360,74) for k in [57,60,64]],bpm=120,patch=commonpatch),ep('B · C4 E4 A4',[e('pad',1,k,3360,74) for k in [60,64,69]],bpm=120,patch=commonpatch)],'clases y duraciones/gain','voicing/inversión')
def impulse(dur):
 z=np.zeros(round(dur*FS));p=fade(wave(1100,.025)*np.exp(-al.t(.025)/.006)*.4);z[:len(p)]=p;return stereo(z)
def reverb_model(x,pre_ms=20,rt60=1.8):
 # synthetic deterministic diffuse FIR: 72 noncoincident taps, exponential envelope to -60dB at RT60, no external IR.
 m=round(rt60*FS);n=round(pre_ms*FS);rg=np.random.default_rng(9072);ir=np.zeros(m+n+1)
 taps=np.unique(np.rint(np.geomspace(1,m,72)).astype(int))
 ir[n+taps]=rg.choice([-1.,1.],len(taps))*10**(-3*taps/m)
 ir[n]+=1.;ir/=np.sqrt(np.sum(ir*ir))
 return np.column_stack([sig.fftconvolve(x[:,k],ir,mode='full')[:len(x)] for k in range(2)])
z=impulse(5)
emit('AU-P2-DELAY','Eco 250/900 ms y difusión',['C09'],[sp('A seco',z,source='impulso original 1100 Hz 25ms'),sp('B 250ms',delay(z,250,.35,.30),ms=250,feedback=.35,wet=.30),sp('C 900ms',delay(z,900,.35,.30),ms=900,feedback=.35,wet=.30),sp('D difusión',z+.30*reverb_model(z),pre_delay_ms=20,rt60_s=1.8,wet=.30)],'misma señal seca, nivel y feedback B/C','tiempo de eco; D algoritmo distinto (no comparar como una variable)')
# C10 common: isolate timing AND gain, not the old combined change.
z=[e('kick',s,36,120,100) for s in [1,5,9,13]]+[e('bass',s,36,960,86) for s in [1,9]]
v=[dict(x,onset_ticks=x['onset_ticks']+480,step=x['step']+2) if x['role']=='bass' else x for x in z]
emit('AU-P2-MIX-C10','Enmascaramiento: tiempo y ganancia por separado',['C10'],[ep('A simultáneo 0,45',z,bpm=120,gain={'bass':.45}),ep('B +250ms 0,45',v,bpm=120,gain={'bass':.45}),ep('C +250ms 0,28',v,bpm=120,gain={'bass':.28})],'mismo kick, C2, gate960, patch, velocity, pan','A/B sólo timing; B/C sólo ganancia; A/C dos variables.')
# original cumulative layer demonstration, shifted event sources match illustrative 4-bar A/B (explicitly new variant not project c1–4)
base=project(5,4,['kick','bass','clap','hat']);ab=project(5,4,['kick','bass'])
pad=project(9,4,['pad']);lead=project(17,4,['lead']);arp=project(21,4,['arp'])
emit('AU-P2-LAYERS','Construir capas y mantener espacio',['G01-02','G02-04','G02-06'],[ep('A kick y bajo',ab,4),ep('B kick bajo + pad',ab+pad,4),ep('C base rítmica + bajo',base,4),ep('D añade pad',base+pad,4),ep('E añade lead',base+pad+lead,4),ep('F añade arp',base+pad+lead+arp,4)],'126 BPM, cada sección 4 compases, partes existentes idénticas al añadir una','densidad/capas; variantes reubicadas a compases 1–4, no audio de artista')
emit('AU-P2-TEXTURE','Textura y articulación',['G01-03'],[ep('A pad ataque180',pad,4),ep('B arp gate120',arp,4)],'126 BPM, misma secuencia armónica y duración','instrumento y articulación, no prueba de una variable ni definición de subestilo')
# Bodzin exercise: no copying artist.
zz=[e('lead',1,60,1920,80)]
emit('AU-P2-TIMBRE-PITCH','Altura frente a timbre',['G02-01'],[ep('A C4 claro',zz,patch={'lead':{'cut':4200}}),ep('B C4 oscuro',zz,patch={'lead':{'cut':450}}),ep('C Eb4 oscuro',change(zz,lambda _:True,note_midi=63),patch={'lead':{'cut':450}})],'gate1920, v80, FM index1,15, gain/pan, tempo','A/B corte; B/C +3 semitonos; ejercicio propio, no timbre Bodzin')
tri=[e('pad',1,n,1920,74) for n in [60,63,67]]
short,sm=evt(tri,patch={'pad':{'a':.02}})
long,lm=evt(tri)
emit('AU-P2-TEXTURE-FX','Ataque y retorno de triada',['G02-02'],[part('A seco ataque20',short,sm),part('B seco ataque180',long,lm),part('C ataque180 + delay',delay(long,357.143,.28,.18),dict(lm,delay={'ms':357.143,'feedback':.28,'wet':.18}))],'Cm, mismas notas/gate/velocity/pan/gain','A/B ataque; B/C retorno; A/C multivariable no prueba aislamiento de una sola variable')
zz=project(5,1,['bass'])
emit('AU-P2-BASS-ROUTE','Bajo: oscilador, filtro, ADSR y LFO',['G03-02'],[ep('A C2 base',zz),ep('B corte modulado',zz,patch={'bass':{'depth':200,'rate':2}})],'C2, gate240,V86, cutoff central900, ADSR y ganancia','LFO 2 Hz ±200 Hz; modelo reinicia por nota, no automatización global')
z=[e('bass',1,36,3360,86)]+[e('pad',1,n,3360,74) for n in [60,63,67]]
emit('AU-P2-REGISTER','Registro: pad una octava más alto',['G03-03'],[ep('A C2 + Cm C4',z),ep('B sólo pad +12', [dict(x,note_midi=x['note_midi']+12) if x['role']=='pad' else x for x in z])],'C2 fijo, clases, gate y niveles iguales','pad +12 semitonos')
# percussion group: exact c1, c14 and c13.
k=project(1,1,['kick']);k4=[dict(x,onset_ticks=x['onset_ticks']+3840*i,bar=i+1) for i in range(4) for x in k]
r=project(14,1,['kick','clap','hat']);r50=change(r,lambda x:x['role']=='hat' and x['step']==7,velocity=50);r60=change(r,lambda x:x['role']=='hat' and x['step']==7,duration_ticks=60)
h13=project(13,1,['hat','openhat'])
emit('AU-P2-PERCUSSION','Percusión por capas, velocity y gate',['G04-01','G04-02','G04-04','G04-06'],[ep('A kick cuatro compases',k4,4),ep('B c14 kick solo',[x for x in r if x['role']=='kick']),ep('C c14 capas V70',r),ep('D c14 hat 7 V50',r50),ep('E c14 hat 7 gate60 V70',r60),ep('F c13 hat cerrado',[x for x in h13 if x['role']=='hat']),ep('G c13 cerrado + abierto',h13)],'126 BPM, ruido fijo por onset/rol; C/E mismo sonido (percusión one-shot ignora gate)','capas, velocity y gate independientemente; F/G añadido de openhat')
# RMS matched before fade via common scale across all segments; measure actual after fade as well.
xs=[fade(wave(440*2**((36-69)/12),1.2,k)) for k in ('sine','triangle','saw')]
emit('AU-P2-C2-SPECTRUM','Tres ondas C2 con RMS igualado',['G05-04'],[sp(k,norm(x,.14),note_midi=36,wave=k,target_rms=.14,duration_s=1.2) for k,x in zip(['sine','triangle','saw'],xs)],'C2, 1,2 s, RMS 0,14','forma de onda, no percepción de sonoridad igual')
# chord voicing, dissonance 
z=project(9,4,['bass','pad'])
roots=[[60,63,67],[56,60,63],[63,67,70],[58,62,65]]
q=[dict(x,note_midi=roots[x['bar']-1][P['chords'][x['bar']-1].index(x['note_midi'])]) if x['role']=='pad' else x for x in z]
emit('AU-P2-VOICING','Conducción de voces frente a posición fundamental',['G06-03'],[ep('A proyecto',z,4),ep('B raíces',q,4)],'raíces del bajo, clases, gate, tempo, patch','voicing pad')
padcm=[e('pad',1,n,3840,74) for n in [60,63,67]]
z=padcm+[e('lead',1,74,240,80),e('lead',5,75,960,80)]
q=padcm+[e('lead',1,74,3840,80)]
emit('AU-P2-TENSION','Tensión y resolución de duración distinta',['G06-04'],[ep('A D5 breve y Eb5',z),ep('B D5 sostenido',q)],'pad Cm, V80, patch, tempo','altura y gate de frase; multivariable explícita')
# lead gate exactly one modification; use same first c17 dry clip in all dependent lessons.
z=project(17,1,['lead']);q=change(z,lambda x:x['step']==10,duration_ticks=240)
assert [(x['onset_ticks'],x['duration_ticks'],x['note_midi'],x['velocity']) for x in z]==[(480,360,75,87),(2160,480,72,76)]
emit('AU-P2-LEAD-GATE-AB','M-A vs M-B: gate de C5',['G07-01','G07-04','G15-03','G16-01'],[ep('A c17 M-A',z),ep('B c17 M-B gate240',q)],'exacto c17, base absoluta 61440 ticks, notas, onsets, velocity, patch FM, pan, gain, seco y cola 1,2 s','sólo gate paso10 480→240 ticks')
z4=project(17,4,['lead','pad'])
z21=project(21,4,['lead','pad','arp'])
arp1=project(21,1,['arp'])
pad1=project(21,1,['pad'])
cnote=[e('arp',1,72,120,78)]
emit('AU-P2-ARP-STAGES','Lead con pad, arpegio seco y capas',['G07-01','G07-02','G08-06','G13-05'],[ep('A c17–20 lead + pad',z4,4),ep('B nota arp C5',cnote),ep('C c21 arp seco',arp1),ep('D c21 acorde sostenido',pad1),ep('E c21–24 lead/pad/arp',z21,4)],'pines y valores del proyecto; B nota aislada, C/D comparación articulación e instrumento','etapas y articulación, no comparar C/D como una variable')
z=project(21,4);q=[dict(x,note_midi=x['note_midi']+2) if x['role'] in ('bass','pad','lead','arp') else x for x in z]
lead17=project(17,1,['lead']);lead17B=change(lead17,lambda _:True) # exact transposition
lead17B=[dict(x,note_midi=x['note_midi']+2) for x in lead17]
emit('AU-P2-TRANSPOSE','Transposición +2, percusión intacta',['G07-03'],[ep('A c17 lead',lead17),ep('B c17 lead +2',lead17B),ep('C c21–24 base',z,4),ep('D c21–24 sólo melódicas +2',q,4)],'duraciones, onsets, velocity, tempo y patch; percusión intacta','+2 MIDI notas melódicas')
zz=[e('lead',1,60,1920,80)]
emit('AU-P2-FM','Índice de fase 0/0,5/1,15',['G08-04'],[ep('A índice 0',zz,patch={'lead':{'fmidx':0}}),ep('B índice 0,5',zz,patch={'lead':{'fmidx':.5}}),ep('C índice 1,15',zz),ep('D evento original c17',project(17,1,['lead']))],'A/B/C nota C4, ratio 2:1, LPF4200, ADSR12/140/0,30/115, gain y pan','índice FM A/B/C; D aplicación original')
z=project(9,1,['pad'])
emit('AU-P2-PAD-ATTACK','Pad ataque 180 frente 20 ms',['G08-05'],[ep('A 180ms',z),ep('B 20ms',z,patch={'pad':{'a':.02}})],'c9 notas, V74 gate3360 (1666,667ms); D240 S0,6 R260 LPF1500','sólo ataque')
# Explicit mathematical crossfade; not a device wavetable engine, sanctioned alternative already present C06.
f=220; t=al.t(1.2);a=wave(f,1.2,'sine');b=wave(f,1.2,'saw')
emit('AU-P2-MORPH','Interpolación matemática de dos ondas (no motor wavetable)',['G08-07'],[sp(f'posición {i:g}',norm(fade((1-i)*a+i*b),.14),note_midi=57,position=i,method='linear crossfade of phase-aligned generated cycle, RMS 0.14') for i in (0,.5,1)],'A3, 220 Hz, RMS igual, duración 1,2 s','mezcla de seno/sierra; analogía técnica no prueba de tabla del hardware')
# Cutoff automation, sample-accurate control lane
z=project(5,4,['bass'])
auto={'role':'bass','bars':[0,1,2,3],'hz':[450,600,900,450]}
emit('AU-P2-AUTOMATION','Automatización global frente a filtro fijo',['G09-02'],[ep('A fijo 900',z,4),ep('B 450/600/900/450',z,4,automation=auto)],'c5–8 mismas notas, gate, patch, gain, ADSR por nota','curva global interpolada lineal por compás, después del cuarto valor se mantiene')
z=project(33,8,['bass','kick','clap','hat','openhat','pad','lead','arp'])
auto2={'role':'bass','bars':[0,4,8],'hz':[450,900,450]}
emit('AU-P2-PERFORMANCE','Apertura y cierre de cutoff, ocho compases',['G09-03'],[ep('A fijo900 c33–40',z,8),ep('B 450→900→450',z,8,automation=auto2)],'eventos y mezcla misma sección c33–40','sólo cutoff de bajo, línea por muestras')
z,zm=evt(project(9,2,['pad']),2,tail=2.2);w=z+.30*reverb_model(z)
emit('AU-P2-REVERB','Pad bypass frente a reverb difusa',['G10-02'],[part('A seco',z,zm),part('B añadido reverb',w,dict(zm,pre_delay_ms=20,rt60_s=1.8,wet=.3,algorithm='72 seeded FIR synthetic taps; RT60 envelope model'))],'mismo pad, señal dry, fader y duración','send añadido a modelo de reverb; no hardware')
z,zm=evt(project(5,1,['bass']))
# explicit nonlinearity x -> tanh(2x); level match whole clip, no clipping normalized individually.
u=np.tanh(2*z);u=u*float(rms(z))/float(rms(u))
emit('AU-P2-SAT','Saturación tanh(2x) y bypass',['G10-03'],[part('A bypass',z,zm),part('B tanh nivel RMS igualado',u,dict(zm,gain_compensation=float(rms(z))/float(rms(np.tanh(2*z))),curve='tanh(2x)'))],'eventos, envolvente, patch, RMS de clip','curva no lineal más compensación explícita de salida')
l,lm=evt(project(21,2,['lead']),2); ar,am=evt(project(21,2,['arp']),2);dry=l+ar
# Shared return only echoes, no duplicated dry.
def echo_only(x):return delay(x,357.143,.28,.18)-x
sendA=dry+echo_only(l+ar);sendB=dry+echo_only(l+.25*ar)
emit('AU-P2-SEND','Envío compartido, señal directa intacta',['G10-04'],[part('A dos envíos 1',sendA,{'lead':lm,'arp':am,'send':[1,1],'delay_ms':357.143,'feedback':.28,'wet':.18}),part('B reduce sólo arp a 0,25',sendB,{'lead':lm,'arp':am,'send':[1,.25],'delay_ms':357.143,'feedback':.28,'wet':.18})],'dry = lead + arp sin modificar, el retorno es 100% ecos','sólo send arp')
z,zm=evt(project(9,2,['pad']),2)
hp=sig.sosfilt(sig.butter(1,150,btype='highpass',fs=FS,output='sos'),z,axis=0)
emit('AU-P2-HP','Pad bypass frente a paso alto 150 Hz',['G11-02'],[part('A bypass',z,zm),part('B HP150',hp,dict(zm,filter={'type':'first order Butterworth highpass','cutoff_hz':150}))],'mismos eventos, patch y fader','HP 150 Hz digital 1er orden; curva fuente aproximación analógica')
# sidechain model: peak envelope, 4:1 dB curve, attack/release smoothing of gain; tune threshold for 3 dB peak (binary search).
ev=project(5,2,['kick','bass'])
k,km=evt([x for x in ev if x['role']=='kick'],2);b,bm=evt([x for x in ev if x['role']=='bass'],2)
det=20*np.log10(np.maximum(np.max(abs(k),axis=1),1e-8))
def sc(th):
 target=np.maximum(0,(det-th)*.75);ar=np.exp(-1/(.005*FS));rr=np.exp(-1/(.1*FS))
 out=np.empty_like(target);v=0.
 for j,x in enumerate(target):q=ar if x>v else rr;v=q*v+(1-q)*x;out[j]=v
 return out
lo,hi=-80,0
for _ in range(18):
 mid=(lo+hi)/2
 if sc(mid).max()>3:lo=mid
 else:hi=mid
gr=sc(hi);reduced=b*10**(-gr[:,None]/20)
emit('AU-P2-SIDECHAIN','Compresión sidechain, comparación real del modelo',['G11-03'],[part('A sin sidechain',k+b,{'kick':km,'bass':bm}),part('B detector kick, bajo reducido',k+reduced,{'kick':km,'bass':bm,'ratio':4,'attack_ms':5,'release_ms':100,'threshold_dbfs':hi,'max_gain_reduction_db':float(gr.max()),'detector':'peak abs channel max; smoothed dB gain only'})],'mismo kick detector/salida, bajo seco y eventos, no copia kick en bajo','reducción del bajo según detector; máximo de control ≈3 dB (no garantiza idéntica reducción audible)')
z,zm=evt(project(21,2),2)
mono=np.repeat(z.mean(1)[:,None],2,axis=1)
emit('AU-P2-MONO','Estéreo frente a pliegue mono',['G11-04'],[part('A mezcla estéreo',z,zm),part('B mono L+R /2',mono,dict(zm,fold='(L+R)/2 both channels'))],'mismo render estéreo fuente, sin normalización separada','fold mono')
# exact eight-bar minimal exercise
a=[]
for bar in range(1,9):
 a += [e('kick',s,36,120,100,b=bar) for s in [1,5,9,13]]
 a += [e('bass',s,36,240,86,b=bar) for s in [3,7,11,15]]
b=change([x for x in a if not (x['role']=='bass' and x['bar'] in (4,7) and x['step']==11)],lambda x:x['role']=='bass' and x['bar'] in (4,7) and x['step']==7,velocity=65)
emit('AU-P2-MINIMAL-8','Minimal: ocho compases A-A-A-B-A-A-B-A',['G14-01'],[ep('A control ocho',a,8),ep('B variantes c4 y c7',b,8)],'root C2, tempo, kick, patch','paso11 eliminado y paso7 V65 en c4/c7, dos variables')
acid=[e('bass',s,n,240,86,b=b) for b in range(1,5) for s,n in zip([3,7,11,15],[36,36,43,39])]
auto3={'role':'bass','bars':[0,1,2,3],'hz':[450,600,750,900]}
emit('AU-P2-ACID-PROGRESS','Bajo acid: corte fijo/progresivo',['G05-05','G14-02'],[ep('A 450 Hz fijo',acid,4,patch={'bass':{'cut':450}}),ep('B 450/600/750/900',acid,4,automation=auto3)],'notas C2 C2 G2 Eb2, paso/gate, patch y gain; filtro 1 polo','corte global; Q y glide de motor externo son opcionales y NO ejecutados')
# stage P00 has an explicit non-audio validation: project metadata/checkpoint, not silence padding.
(R/'evidence/audio-delta-manifest.json').write_text(json.dumps(A,ensure_ascii=False,indent=2))
print('generated',len(A),'pairs',sum(x['wav']['bytes']+x['mp3']['bytes'] for x in A))

"""F07 sources. Pure vector layout, exact native dimensions and explicit ID mapping.
No PDF writer or audio renderer is called here."""
from pathlib import Path
import math, json, re, hashlib, csv
from collections import Counter
import numpy as np
from reportlab.graphics.shapes import Drawing, Rect, String, Line, PolyLine, Group
from reportlab.graphics.barcode import qr
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from fontTools.ttLib import TTFont as FT
R=Path(__file__).resolve().parents[1]
I=R/'inputs'
P=json.load(open(I/'project.json')); A={a['id']:a for a in json.load(open(I/'audio-manifest.json'))}
DELTA=json.load(open(I/'AUDIO-DELTA-LESSONS.json'))
C={k:HexColor(v) for k,v in dict(paper='#F7F5EE',white='#FFFFFF',ink='#172B39',muted='#4B606A',line='#D2D9D5',teal='#076B65',light='#DCECE5',blue='#245EB4',kick='#B4482D',bass='#087F75',chord='#5B4DB4',lead='#245EB4',fx='#946200',ochre='#D3A54B',navy='#203C4D').items()}
FONTS={'Body':'/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf','Bold':'/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf','Title':'/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf','Glyph':'/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','GlyphBold':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'}
for n,f in FONTS.items():
 pdfmetrics.registerFont(TTFont(n,f))
CMAPS={n:FT(f).getBestCmap() for n,f in FONTS.items()}
def text_runs(s,font):
 runs=[]
 for ch in str(s):
  f=font if ord(ch) in CMAPS[font] else ('GlyphBold' if font in ('Title','Bold') else 'Glyph')
  if ord(ch) not in CMAPS[f]:raise ValueError(('unsupported glyph',ch,ord(ch)))
  if runs and runs[-1][0]==f: runs[-1]=(f,runs[-1][1]+ch)
  else:runs.append((f,ch))
 return runs
def glyph_width(s,font,size):
 return sum(pdfmetrics.stringWidth(txt,f,size) for f,txt in text_runs(s,font))
RULES={}
for l in (R/'src/registry.txt').read_text().splitlines():
 id,kind,data,title,state,ids,note=l.split('|')
 assert id not in RULES
 RULES[id]=dict(id=id,kind=kind,key=data,title=title,audio_state=state,audio=ids.split(',') if ids else [],audio_note=note)
def note(n):return ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'][int(n)%12]+str(int(n)//12-1)
def ev(bar,roles):
 return [dict(e) for e in P['events'] if e['bar']==bar and e['role'] in roles]
def synth(role,step,n,gate=120,v=70,bar=1,shift=0):
 return dict(role=role,step=step,bar=bar,note_midi=n,duration_ticks=gate,velocity=v,onset_ticks=(bar-1)*3840+(step-1)*240+shift,accent=False)
def grp(label,events,bar=1):
 return dict(label=label,bar=bar,events=events)
def localize(e,bar):return e['onset_ticks']-(bar-1)*3840
def groups(key):
 if key=='common03':
  a=A['AU-C03-A']['recipe']['midi_events'];b=A['AU-C03-B']['recipe']['midi_events']
  return [grp('Percusión 120 BPM',[{**e,'step':e['onset_ticks']//240+1} for e in a]),grp('Piano roll 120 BPM',[{**e,'role':'nota','step':e['onset_ticks']//240+1} for e in b])]
 if key=='common05':
  z=A['AU-C05-A']['recipe']['midi_events'];return [grp('C mayor / C menor',[{**e,'role':'acorde','step':e['onset_ticks']//240+1} for e in z if e['onset_ticks']<3840]),grp('Arpegio',[{**e,'role':'arp','onset_ticks':e['onset_ticks']-3840,'step':(e['onset_ticks']-3840)//240+1} for e in z if e['onset_ticks']>=3840])]
 if key=='hatAB':
  return [grp('A · c14',ev(14,['kick','clap','hat']),14),grp('B · c15',ev(15,['kick','clap','hat']),15)]
 if key=='kick1':return [grp('Kick · c1',ev(1,['kick']),1)]
 if key=='percussionAB':
  a=ev(14,['kick']);b=ev(14,['kick','clap','hat']);bb=[{**e,'velocity':50} if e['role']=='hat' and e['step']==7 else e for e in b]
  return [grp('A · kick',a,14),grp('B · capas',b,14),grp('Variante · V50',bb,14)]
 if key=='hats13':return [grp('c13 · hats',ev(13,['hat','openhat']),13)]
 if key=='bass5':return [grp('c'+str(b)+' · '+note(P['roots'][(b-1)%4]),ev(b,['bass']),b) for b in range(5,9)]
 if key=='bassAB':
  k=[synth('kick',s,36,120,100) for s in [1,5,9,13]]
  return [grp('A · simultáneo',k+[synth('bass',s,36,240,86) for s in [1,5,9,13]]),grp('B · contratiempo',k+[synth('bass',s,36,240,86) for s in [3,7,11,15]])]
 if key=='acid':
  z=[synth('bass',s,n,240,86) for s,n in zip([3,7,11,15],[36,36,43,39])]
  return [grp('A 450 Hz',z),grp('B 900 Hz',z)]
 if key=='tension':
  return [grp('A · resolución',[synth('nota',1,74,240,80),synth('nota',5,75,960,80)]),grp('B · tensión',[synth('nota',1,74,3840,80)])]
 if key=='lead17':return [grp('Lead · c17',ev(17,['lead']),17)]
 if key=='arp21':return [grp('Arp · c21',ev(21,['arp']),21)]
 if key=='leadAB':
  z=ev(17,['lead']);assert [(e['onset_ticks'],e['duration_ticks'],e['note_midi'],e['velocity']) for e in z]==[(61920,360,75,87),(63600,480,72,76)]
  return [grp('A · M-A (base)',z,17),grp('B · M-B (delta)',[{**e,'duration_ticks':240} if e['step']==10 else e for e in z],17)]
 if key=='transpose':
  z=ev(17,['lead']);return [grp('A · original',z,17),grp('B · +2 st',[{**e,'note_midi':e['note_midi']+2} for e in z],17)]
 if key=='rhythm13':return [grp('c'+str(b),ev(b,['kick','clap','hat','openhat']),b) for b in range(13,17)]
 if key=='leadarp':return [grp('Lead · c17',ev(17,['lead']),17),grp('Lead/arp · c21',ev(21,['lead','arp']),21)]
 if key=='minimal':
  k=[synth('kick',s,36,120,100) for s in [1,5,9,13]];z=k+[synth('bass',s,36,240,86) for s in [3,7,11,15]]
  return [grp('A · c3 base',z),grp('B · c3 variante',[{**e,'velocity':65} if e['role']=='bass' and e['step']==7 else e for e in z if not(e['role']=='bass' and e['step']==11)])]
 if key=='group':
  return [grp('A · 4 pasos',[{**synth('arp',s,72,120,70),'accent':i%3==0} for i,s in enumerate([1,5,9,13])]),grp('B · 3 pasos',[{**synth('arp',s,72,120,70),'accent':i%3==0} for i,s in enumerate([1,4,7,10,13,16])])]
 if key=='returnAB':
  z=ev(32,['hat']);return [grp('A · c32',z,32),grp('B · c32',[e for e in z if e['step']<13],32),grp('Kick · c33 (ambas)',ev(33,['kick']),33)]
 raise KeyError(key)
def Rct(d,x,y,w,h,fill='white',border='line'):
 d.add(Rect(x,y,w,h,rx=3,ry=3,fillColor=C[fill],strokeColor=C[border],strokeWidth=.7))
def ln(d,x,y,x2,y2,c='line',sw=1):
 d.add(Line(x,y,x2,y2,strokeColor=C[c],strokeWidth=sw))
def st(d,s,x,y,sz=13,c='ink',font='Body',anchor='start'):
 runs=text_runs(s,font);w=glyph_width(s,font,sz);x-=w/2 if anchor=='middle' else w if anchor=='end' else 0
 for f,t in runs:
  d.add(String(x,y,t,fontName=f,fontSize=sz,fillColor=C[c],textAnchor='start'));x+=pdfmetrics.stringWidth(t,f,sz)
def wrap(s,width,size,font='Body'):
 s=re.sub(r'\*\*','',s);result=[]
 for paragraph in s.splitlines() or ['']:
  t=''
  for word in paragraph.split():
   if glyph_width(word,font,size)>width: raise ValueError(('oversize word',word,width,size))
   line=(t+' '+word).strip()
   if t and glyph_width(line,font,size)>width:result.append(t);t=word
   else:t=line
  if t:result.append(t)
 return result
def block(d,s,x,y,w,size=14,font='Body',color='ink'):
 for l in wrap(s,w,size,font):st(d,l,x,y-size,size,color,font);y-=size*1.30
 return y
def make_rows(d,rows,w,sz,kind):
 y=d.height-12
 for i,s in enumerate(rows):
  ls=wrap(s,w-43,sz,'Body'); h=len(ls)*sz*1.30+14
  Rct(d,4,y-h,w-8,h,'light' if i%2==0 else 'white')
  st(d,('ABCD'[i] if kind=='compare' and i<4 else str(i+1).zfill(2)),10,y-sz-5,sz,'teal','Bold')
  block(d,s,35,y-6,w-43,sz);y-=h+5
  if kind=='route' and i<len(rows)-1:ln(d,19,y+5,19,y,'teal',1.5)
 return y
def row_graph(rows,w,sz,kind):
 h=17+sum(len(wrap(s,w-43,sz))*sz*1.30+19 for s in rows)
 d=Drawing(w,h);make_rows(d,rows,w,sz,kind);return d
def plot(w,sz,series,xmax,ymin,ymax,xlabel,ylabel,xticks,yticks,caption):
 h=220 if w>=500 else 230;d=Drawing(w,h)
 x0=50; x1=w-28;y0=43;y1=h-46
 X=lambda a:x0+(x1-x0)*a/xmax
 Y=lambda a:y0+(y1-y0)*(a-ymin)/(ymax-ymin)
 for a in yticks:
  ln(d,x0,Y(a),x1,Y(a));st(d,f'{a:g}',x0-6,Y(a)-4,sz,'muted',anchor='end')
 for a in xticks:
  ln(d,X(a),y0,X(a),y1);st(d,f'{a:g}',X(a),y0-17,sz,'muted',anchor='middle')
 st(d,ylabel,x0,y1+12,sz,'muted')
 st(d,xlabel,x1,y0-34,sz,'muted',anchor='end')
 for i,(name,pts) in enumerate(series):
  col='teal' if i==0 else 'blue';coords=[k for a,b in pts for k in (X(a),Y(b))]
  d.add(PolyLine(coords,strokeColor=C[col],strokeWidth=2))
  st(d,name,x0+i*(x1-x0)/2,h-15,sz,col,'Bold')
 return d
def curves(k,w,s):
 import numpy as np
 B=lambda a,b,n=150:np.linspace(a,b,n)
 if k in ['common07','padAB']:
  if k=='common07':a,b,de,ss,off,rel=50,200,100,.6,500,200
  else:a,b,de,ss,off,rel=180,20,240,.6,1666.667,260
  pts=lambda a:[(0,0),(a,1),(a+de,ss),(off,ss),(off+rel,0)]
  return plot(w,s,[(f'A {a} ms',pts(a)),(f'B {b} ms',pts(b))],off+rel,0,1,'ms','Nivel',[0,round(off/2),round(off)],[0,.5,1],'ADSR lineal')
 if k=='bassenv':
  a,de,ss,off,rel=5,90,.35,119.047619,60
  return plot(w,s,[('ADSR · por nota',[(0,0),(a,1),(a+de,ss),(off,ss),(off+rel,0)])],off+rel,0,1,'ms desde Note On','Nivel',[0,60,120,179],[0,.5,1],'ADSR')
 if k=='lfo':
  t=B(0,2);return plot(w,s,[('A sin LFO',list(zip(t,t*0+1000))),('B ±200 Hz',list(zip(t,1000+200*np.sin(4*np.pi*t))))],2,750,1250,'s','Hz',[0,.5,1,1.5,2],[800,1000,1200],'Corte')
 if k in ['automation','performance']:
  vals=[450,600,900,450] if k=='automation' else [450,900,450]
  ts=[0,1,2,3] if k=='automation' else [0,4,8]
  return plot(w,s,[('Variante delta',list(zip(ts,vals))),('Referencia 900',[(0,900),(ts[-1],900)])],ts[-1],350,1000,'compases','Hz',ts,[450,600,900],'No render')
 if k in ['filter900','filtercommon','highpass']:
  # Frequency axis log2, labels in octave index converted by caption; explicit labels in Hz via separate rows
  t=B(0,6);f=50*2**t
  def lp(c):
   a=1-np.exp(-2*np.pi*c/44100);return np.maximum(-30,20*np.log10(abs(a/(1-(1-a)*np.exp(-2j*np.pi*f/44100)))))
  if k in ['filter900','filtercommon']:
   a,b=(900,450) if k=='filter900' else (1100,350);ser=[(f'{a} Hz',list(zip(t,lp(a)))),(f'{b} Hz',list(zip(t,lp(b))))]
  else:ser=[('Bypass',list(zip(t,t*0))),('HP 150 Hz',list(zip(t,20*np.log10(f/np.sqrt(f*f+150**2)))))]
  return plot(w,s,ser,6,-30,0,'octavas desde 50 Hz','dB',[0,2,4,6],[-30,-20,-10,0],'Respuesta de modelo')
 if k=='kickenv':
  t=B(0,260);return plot(w,s,[('Amplitud',list(zip(t,np.exp(-t/72))))],260,0,1,'ms','Nivel',[0,65,130,195,260],[0,.5,1],'Decay')
 if k=='kick':
  t=B(0,260);return plot(w,s,[('Pitch',list(zip(t,49+100*np.exp(-t/26))))],260,0,160,'ms','Hz',[0,65,130,195,260],[0,49,100,150],'Pitch')
 if k in ['clap','hats']:
  t=B(0,230 if k=='hats' else 190)
  if k=='hats':v=[('Cerrado',np.where(t<=85,np.exp(-t/18),0)),('Abierto',np.exp(-t/55))]
  else:v=[('Golpe 1',np.exp(-t/35)),('Golpe 2',np.where(t>=13,.65*np.exp(-np.maximum(t-13,0)/23),0))]
  return plot(w,s,[(n,list(zip(t,q))) for n,q in v],t[-1],0,1,'ms','Nivel relativo',[0,round(t[-1]/2),int(t[-1])],[0,.5,1],'Modelo envolvente')
 if k=='delay':
  pts=[(0,1),(0.1,0)]
  for i in range(1,7):pts.extend([(i*357.143-.1,0),(i*357.143,.18*.28**(i-1)),(i*357.143+.1,0)])
  return plot(w,s,[('Seco + ecos',pts)],2144,0,1,'ms','Ganancia',[0,714,1429,2143],[0,.5,1],'Ecos')
 if k=='reverb':
  t=B(0,1820);z=np.where(t>=20,10**(-3*(t-20)/1800),0)
  return plot(w,s,[('Cola teórica',list(zip(t,z)))],1820,0,1,'ms','Nivel',[0,600,1200,1800],[0,.5,1],'No render')
 if k=='saturation':
  t=B(0,2);return plot(w,s,[('A lineal',list(zip(t,t-1))),('B tanh',list(zip(t,np.tanh(2*(t-1)))))],2,-1,1,'x + 1','Salida',[0,1,2],[-1,0,1],'No render')
 raise KeyError(k)
def timing_graph(k,w,s):
 if k=='common02':a,b,total=250,1000/3,500
 else:a,b,total=60/126*1000/4,60/126*1000*(240+29)/960,60/126*1000/2
 d=Drawing(w,126);x=14;ww=w-28
 for j,(name,p) in enumerate([('A · recto',a),('B · swing',b)]):
  y=98-j*55;st(d,f'{name} · {p:.2f} + {total-p:.2f} ms',x,y,s,'ink','Bold')
  Rct(d,x,y-29,ww*p/total,22,'blue','blue');Rct(d,x+ww*p/total,y-29,ww*(1-p/total),22,'bass','bass')
 return d
def event_graph(g,w,s):
 # Native-size timeline with identical axes. Split tracks into lines, no tiny cell labels.
 z=g['events']; labs=sorted({(e.get('role','nota'),e['note_midi'] if e.get('role','nota') in ['lead','arp','nota','acorde','bass'] else 0) for e in z},key=lambda q:(q[0],-q[1]))
 h=62+len(labs)*27;d=Drawing(w,h);x0=75;x1=w-28;ww=x1-x0
 st(d,g['label']+' · ticks',5,h-16,s,'teal','Bold')
 for i in range(5):
  x=x0+i*ww/4;ln(d,x,33,x,h-26,'line');st(d,str(i*960),x,16,s,'muted',anchor='middle')
 for j,(role,n) in enumerate(labs):
  y=h-48-j*27;st(d,note(n) if n else role,2,y+2,s,'ink','Bold');ln(d,x0,y-3,x1,y-3)
  for e in z:
   if e.get('role','nota')!=role or (n and e['note_midi']!=n):continue
   o=localize(e,g['bar']);b=x0+ww*o/3840;dur=ww*e['duration_ticks']/3840
   Rct(d,b,y-2,dur,14,'blue' if role in ['lead','arp','nota','acorde'] else 'bass' if role=='bass' else 'kick')
   if e.get('accent'):ln(d,b,y+14,b+dur,y+14,'ochre',2.5)
 # table below separately, exact onsets and gates on same axes
 return d
def event_rows(g):
 z=g['events'];out=[]
 for r in sorted(set(e.get('role','nota') for e in z)):
  evs=[e for e in z if e.get('role','nota')==r]
  nick=lambda e: ('MIDI '+str(e['note_midi'])+' (disparo)' if r in ['kick','clap','hat','openhat'] else note(e['note_midi']))
  if all(e['duration_ticks']==evs[0]['duration_ticks'] and e['velocity']==evs[0]['velocity'] and e['note_midi']==evs[0]['note_midi'] for e in evs):
   e=evs[0];out.append(f"{r} {nick(e)}: pasos {','.join(str(q['step']) for q in evs)}; gate {e['duration_ticks']} t; V{e['velocity']}; ticks {','.join(str(localize(q,g['bar'])) for q in evs)}.")
  else:
   for e in evs:
    o=localize(e,g['bar']);out.append(f"{r} {nick(e)} · p{e['step']} · tick {o} · gate {e['duration_ticks']} · V{e['velocity']}" + (f" · {e['duration_ticks']*60000/(126*960):.2f} ms" if r=='lead' else ''))
 return out
def arrangement(k,w,s):
 a,b=map(int,k.split('-'));bars=list(range(a,b+1));chunks=[bars[i:i+8] for i in range(0,len(bars),8)]
 # each segment one row; exact counts per block, accessible labels in companion text.
 d=Drawing(w,32+len(chunks)*37);x0=60;ww=w-x0-8
 for j,bs in enumerate(chunks):
  y=d.height-22-j*37;st(d,f'{bs[0]}–{bs[-1]}',2,y,s,'ink','Bold'); cell=ww/8
  for i,r in enumerate(P['roles']):
   xx=x0+i*cell;n=len({e['bar'] for e in P['events'] if e['bar'] in bs and e['role']==r});Rct(d,xx,y-22,cell-2,17,'white'); 
   if n:Rct(d,xx,y-22,(cell-2)*n/len(bs),17,'teal','teal')
   st(d,str(n),xx+(cell-2)/2,y-19,s,'white' if n==len(bs) else 'ink','Bold',anchor='middle')
  ln(d,x0,y-26,w-8,y-26)
 return d
def keyboard(w,s):
 d=Drawing(w,120);white=[60,62,64,65,67,69,71,72];black=[(0,61),(1,63),(3,66),(4,68),(5,70)];kw=(w-10)/8;x0=5
 for i,n in enumerate(white):
  x=x0+i*kw;Rct(d,x,15,kw-1,90,'white','ink');st(d,note(n),x+kw/2,36,s,'ink','Bold','middle');st(d,str(n),x+kw/2,20,s,'ink',anchor='middle')
 for i,n in black:
  x=x0+(i+1)*kw-kw*.32;Rct(d,x,60,kw*.64,45,'ink','ink');st(d,str(n),x+kw*.32,73,s,'white','Bold','middle')
 return d
def fourwaves(w,s):
 d=Drawing(w,190);x0=83;ww=w-x0-10;t=np.linspace(0,2,200);phase=t%1
 vals=[np.sin(2*np.pi*t),1-4*abs(phase-.5),np.where(phase<.5,1,-1),2*phase-1]
 for i,(name,z) in enumerate(zip(['Seno','Triángulo','Cuadrada','Sierra'],vals)):
  y=160-i*42;st(d,name,3,y-4,s,'ink','Bold');ln(d,x0,y,x0+ww,y)
  d.add(PolyLine([k for a,b in zip(t,z) for k in (x0+a*ww/2,y+b*14)],strokeColor=C['teal'],strokeWidth=1.5))
 st(d,'0',x0,7,s,'muted');st(d,'9,09 ms',x0+ww,7,s,'muted',anchor='end')
 return d
def commonextras(r,w,s):
 id=r['id'];f=lambda rows:('figure',row_graph(rows,w,s,'route'))
 if id=='C02':return [f(['GR-003: 16 semicorcheas a 120 BPM.','Pulso 1 pasos 1–4 · ticks 0–720; pulso 2 pasos 5–8 · 960–1680','Pulso 3 pasos 9–12 · 1920–2640; pulso 4 pasos 13–16 · 2880–3600','3/4: 12 pasos; seis corcheas en 6/8 no equivalen a 6 negras.'])]
 if id=='C04':return [('fact','GR-007: teclado C4–C5, números MIDI; negras en sus ubicaciones reales.'),('figure',keyboard(w,s)),f(['GR-008: desde C4: tercera menor 3 st, mayor 4 st, quinta justa 7 st','GR-009: C mayor 0,2,4,5,7,9,11; A menor 0,2,3,5,7,8,10.'])]
 if id=='C05':return [f(['GR-010: C4/E4/G4 cambia a C4/Eb4/G4; tercera cambia, raíz y quinta fijas.','GR-011: I C → vi Am → IV F → V G, un compás cada uno: ejercicio diferente del audio C05.','EX-C05: A3/C4/E4 (57/60/64) → C4/E4/A4 (60/64/69).'])]
 if id=='C06':return [('fact','GR-012: ondas ideales 220 Hz, dos ciclos, no PCM medido.'),('figure',fourwaves(w,s)),f(['GR-013: OSC → filtro → VCA; FM/PM: moduladora → fase de portadora; wavetable: índice de tabla (si existe).'])]
 if id=='C08':return [f(['GR-017: LFO → destino (cutoff); ADSR → VCA; audio OSC → filtro → VCA.','GR-018: automatización por tiempo del proyecto, no se reinicia por nota; parameter lock por evento.'])]
 if id=='C09':return [('fact','GR-019: ruta directa y retorno; GR-020: delay 250 ms, feedback 0,35, wet 0,30 en la implementación.')]
 if id=='C10':return [f(['GR-021: pistas y ganancias → bus; pan reparte L/R; comprobar mono.','GR-022: EQ ganancia dB, corte Hz y Q; no son el mismo parámetro.','GR-023: kick → detector; bajo → compresor → bus, detector no se suma al audio.','GR-024: c1 percusión → c2 añade bajo → c3 varía hats → c4 retorno; ejercicio sin audio dedicado.'])]
 return []

def pair_drawings(a,b,w):
 d=Drawing(w,max(a.height,b.height))
 for j,q in enumerate([a,b]):
  g=Group();g.add(q);g.translate(j*(q.width+18),d.height-q.height);d.add(g)
 return d
def graph_parts(r,w,s):
 k=r['key'];typ=r['kind']
 if typ=='measure':
  if k=='peaks':
   z=json.load(open(I/'MEASURED-PEAKS.json'));n=len(z['peaks']);pts=[(i*z['duration']/n,v) for i,v in enumerate(z['peaks'])]
   return [('figure',plot(w,s,[('Pico por ventana',pts)],z['duration'],0,1,'s','Amplitud',[0,30,60,90],[0,.5,1],'Medido'))]
  z=json.load(open(I/'F06-final-checks.json'))['spectrum']
  d=Drawing(w,220);x0=48;ww=w-x0-22
  vals=[220,440,660,880,1100];mx=.32
  for i,q in enumerate(z):
   y=108-i*0 # shared axes: paired bars
   for j,f in enumerate(vals):
    v=q['peaks'][str(f)];x=x0+j*ww/5+i*ww/12
    Rct(d,x,35,ww/13,max(.2,min(1,v/mx)*150),'teal' if i==0 else 'blue','teal' if i==0 else 'blue')
    if i==0:st(d,str(f),x+ww/12,15,s,'ink',anchor='middle')
  for v in [0,.16,.32]:
   yy=35+v/mx*150;ln(d,x0,yy,w-8,yy);st(d,f'{v:.2f}',x0-5,yy-3,s,'muted',anchor='end')
  st(d,'A seno',x0,202,s,'teal','Bold');st(d,'B parciales',x0+ww/2,202,s,'blue','Bold')
  return [('figure',d),('fact','Eje horizontal Hz; vertical amplitud pico FFT normalizada. Ventana Hann 0,5 s; resolución 2 Hz. Valores exactos en F06-final-checks.json.')]
 if typ in ['compare','route']:return [('figure',row_graph(k.split(';'),w,s,typ))]
 if typ=='events':
  if k=='leadAB':
   gs=groups(k)
   if w>=500:
    gw=(w-18)/2; a,b=[event_graph(g,gw,s) for g in gs]
    d=Drawing(w,max(a.height,b.height))
    for j,q in enumerate([a,b]):
     g=Group();g.add(q);g.translate(j*(gw+18),0);d.add(g)
   else:
    a,b=[event_graph(g,w,s) for g in gs];d=Drawing(w,a.height+b.height+6)
    for q,y in [(a,b.height+6),(b,0)]:
     g=Group();g.add(q);g.translate(0,y);d.add(g)
   return [('figure',d),('fact','A y B: E♭5 MIDI 75 · paso 3 · tick 61920 (local 480) · gate 360 · V87 · 178,57 ms.'),('fact','C5 MIDI 72 · paso 10 · tick 63600 (local 2160) · V76.'),('fact','A gate C5 480 = 238,10 ms; B gate C5 240 = 119,05 ms. Sólo cambia duración; patch FM, pan y ganancia 0,14 idénticos. A/B renderizado; escucha humana pendiente.')]
  ret=[]
  if k in ['hatAB','returnAB','bassAB','acid','minimal','group','transpose','percussionAB']:
   gs=groups(k); first=gs[:2]
   if w>=500:
    gw=(w-18)/2;a,b=[event_graph(g,gw,s) for g in first];d=Drawing(w,max(a.height,b.height))
    for j,q in enumerate([a,b]):
     g=Group();g.add(q);g.translate(j*(gw+18),d.height-q.height);d.add(g)
   else:
    a,b=[event_graph(g,w,s) for g in first];d=Drawing(w,a.height+b.height+6)
    for q,y in [(a,b.height+6),(b,0)]:
     g=Group();g.add(q);g.translate(0,y);d.add(g)
   ret.append(('figure',d))
   for g in first:
    ret.append(('fact',g['label']));ret.extend(('fact',x) for x in event_rows(g))
   for g in gs[2:]:
    ret.append(('figure',event_graph(g,w,s)));ret.extend(('fact',x) for x in event_rows(g))
   return ret
  for g in groups(k):
   ret.append(('figure',event_graph(g,w,s)))
   # exact event details, readable table; split further by layout if needed
   ret.extend(('fact',x) for x in event_rows(g))
  if k=='leadAB':ret.append(('fact','A y B: tick absoluto 61920 y 63600; relativos 480 y 2160. Mismos ejes, patch FM y ganancia 0,14. A/B renderizado; escucha humana pendiente.'))
  return ret
 if typ=='arrangement':
  a,b=map(int,k.split('-'));rows=[]
  for x in range(a,b+1,8):
   e=min(x+7,b);rows.append(f"{x}–{e}: "+', '.join(f"{r} {len({q['bar'] for q in P['events'] if x<=q['bar']<=e and q['role']==r})}" for r in P['roles']))
  return [('figure',arrangement(k,w,s)),('fact','Columnas: kick, clap, hat, openhat, bass, pad, lead, arp. Valores = compases activos.' )]+[('fact',x) for x in rows]
 if typ=='harmony':
  rows=[f"{n}: "+' / '.join(note(v)+f" ({v})" for v in ns)+f" · raíz {note(P['roots'][i])}" for i,(n,ns) in enumerate(zip(['Cm','Ab/C','Eb','Bb/D'],P['chords']))]
  if k=='inversions':rows+=['B: Ab3/C4/Eb4 (56/60/63); Bb3/D4/F4 (58/62/65). B renderizado como variante delta.']
  if k=='lab':
   rows+=['B: '+', '.join('/'.join(map(str,ns)) for ns in A['AU-LAB-HARMONY']['recipe']['chords_B']),'Raíces B: 36/41/32/34.']
  return [('figure',row_graph(rows,w,s,'table'))]
 if typ=='mix':
  vals=P['gains_linear'] if k=='gains' else P['pan'];d=Drawing(w,230);x0=80;ww=w-x0-60
  for i,(n,v) in enumerate(vals.items()):
   y=205-i*25;st(d,n,3,y,s,'ink','Bold');Rct(d,x0,y-3,ww,14,'white')
   if k=='gains':Rct(d,x0,y-3,ww*v/.5,14,'bass','bass');st(d,f'{v:.2f}',w-5,y,s,'ink',anchor='end')
   else:
    ln(d,x0+ww/2,y-5,x0+ww/2,y+13,'muted');a=x0+ww*(v+1)/2;Rct(d,min(a,x0+ww/2),y-3,max(1,abs(a-(x0+ww/2))),14,'teal','teal');st(d,f'{v:+.2f}',w-5,y,s,'ink',anchor='end')
  facts=['Ganancia dB = 20 log10(g): '+', '.join(f'{n} {20*math.log10(v):.1f}' for n,v in vals.items())] if k=='gains' else ['Centro = 0; extremo izquierdo -1, derecho +1.']
  return [('figure',d)]+[('fact',x) for x in facts]
 if typ=='curves':
  if k=='common07' and w>=500:
   ww=(w-18)/2
   return [('figure',pair_drawings(curves(k,ww,s),curves('filtercommon',ww,s),w)),('fact','Izquierda ADSR: tiempo desde Note On. Derecha LPF: eje logarítmico de octavas desde 50 Hz. AU-C07-B y AU-C07-A, respectivamente.')]
  ret=[('figure',curves(k,w,s))]
  if k=='common07':ret.append(('figure',curves('filtercommon',w,s)))
  if k=='kick':ret.append(('figure',curves('kickenv',w,s)))
  if k=='automation':ret.append(('fact','Contraste: envolvente del bajo reiniciada por Note On (modelo lineal local, no automatización).'));ret.append(('figure',curves('bassenv',w,s)))
  return ret
 if typ=='waves':
  t=np.linspace(0,10,300);ww=(w-18)/2 if w>=500 else w;d=plot(ww,s,[('A 220 Hz',list(zip(t,np.sin(2*np.pi*.220*t)))),('B 440 Hz',list(zip(t,np.sin(2*np.pi*.440*t))))],10,-1,1,'ms','Amplitud relativa',[0,2,4,6,8,10],[-1,0,1],'Modelo')
  t0=np.linspace(0,20,300);old=plot(ww,s,[('100 Hz',list(zip(t0,np.sin(2*np.pi*.100*t0)))),('200 Hz',list(zip(t0,np.sin(2*np.pi*.200*t0))))],20,-1,1,'ms','Amplitud relativa',[0,5,10,15,20],[-1,0,1],'Modelo histórico')
  return ([('fact','Izquierda GR-001 100/200 Hz, otro ejemplo. Derecha AU-C01-A 220/440 Hz, receta real.'),('figure',pair_drawings(old,d,w))] if w>=500 else [('fact','GR-001 histórico: esquema de cálculo 100/200 Hz, NO corresponde al audio.'),('figure',old),('fact','AU-C01-A: esquema de 220/440 Hz correspondiente a la receta del audio.'),('figure',d)])+[('figure',row_graph(['Timbre A: 220 Hz, componente 1.','Timbre B: 220/440/660 Hz, pesos 1/0,5/0,333 antes de igualar RMS.','No es FFT medida; amplitud de onda normalizada.'],w,s,'compare'))]
 if typ=='timing':return [('figure',timing_graph(k,w,s))]
 raise KeyError(typ)
def source_lessons():
 fm=json.load(open(I/'FOUNDATION-MAP.json'))
 raw=(I/'FUNDAMENTOS-COMUNES-V1.0.md').read_text()
 u=re.split(r'^## (C\d\d) · ',raw,flags=re.M)
 ls=[]
 for i in range(1,len(u),2):
  id=u[i];title,b=u[i+1].split('\n',1);b=b.split('\n## Rúbrica común')[0].strip()
  ls.append(dict(id=id,ch='00',title=re.sub(r' \((?:página equivalente )?\d+\)$','',title),body=b,exercise='Véase EX-'+id+' en el texto íntegro.',diagnostic='Solución y error frecuente en el fundamento.'))
 for line in (R/'src/genre.txt').read_text().splitlines():
  if not line:continue
  if line.startswith('#'):ch=line[1:3];i=0;continue
  i+=1;t,g,a,b,e,f=line.split('|')
  ls.append(dict(id=f'G{ch}-{i:02}',ch=ch,title=t,body=b,exercise=e,diagnostic=f,legacy_graph=g,legacy_audio=a))
 assert set(RULES)=={l['id'] for l in ls} and len(ls)==86
 return ls
def recipe_lead_gate_ab():
 return A['AU-P2-LEAD-GATE-AB']['recipe']
def section_text(d,head,body,x,y,w,s,fill=None):
 # Layout measured using exact Noto glyph advances; each unit checks available space before drawing.
 if fill:Rct(d,x,y-(len(wrap(body,w-20,s))*s*1.3+37),w,len(wrap(body,w-20,s))*s*1.3+37,fill)
 x+=10 if fill else 0;w-=20 if fill else 0
 st(d,head,x,y-15,s,'teal','Bold')
 return block(d,body,x,y-23,w,s)-12
def audio_contents(r):
 return [(id,A[id]['title'],A[id]['drive']['url']) for id in r['audio']]
def content_items(l,w,s):
 r=RULES[l['id']]
 # Different pedagogical layouts: compare begins with evidence, procedural groups begin with action,
 # conceptual opens with explanation, analyses with data. No content repeated as filler.
 typ=r['kind']; style='comparación A/B' if ('AB' in r['key'] or typ=='compare' or r['audio_state']=='NEW_AUDIO') else 'procedimiento secuencial' if typ=='route' else 'taller progresivo' if l['ch'] in ['13','14'] else 'análisis gráfico' if typ in ['events','arrangement','curves','timing','waves','harmony','mix'] else 'diagnóstico'
 if l['id'] in ['G11-02','G11-03','G14-06','G16-02']:style='diagnóstico'
 title=('Esquema / receta propuesta' if r['audio_state'] in ['PARTIAL','NEW_AUDIO','RELATED','DOCUMENTARY','NON_AUDIO'] else 'Datos / modelo documentado (no captura)')
 graph=[('heading',title+': '+r['title'])]+graph_parts(r,w,s)+commonextras(r,w,s)
 # always label reference vs exact audio (mixed cases differentiated by explicit note)
 aud=[('heading',{'EXACT':'Escucha · correspondencia objetiva en receta','PARTIAL':'Escucha · referencia parcial','NEW_AUDIO':'Escucha · comparación pendiente','RELATED':'Escucha · referencia contextual','DOCUMENTARY':'Referencia documental y límites de escucha','NON_AUDIO':'Verificación sin audio'}[r['audio_state']]),('text',r['audio_note'])]
 for q in audio_contents(r):
  seg=[x for x in DELTA.get(l['id'],{}).get('segments',[]) if x['audio']==q[0]]
  if seg:
   aud += [('text',f"{x['label']} · {x['start_s']:.2f}–{x['end_s']:.2f} s del archivo.") for x in seg]
  aud.append(('audio',q))
 if l['id'] in DELTA:
  aud.append(('fact','Integridad objetiva verificada; escucha perceptiva humana pendiente.' if r['audio'] else 'Verificación documental; prueba física y escucha no aplicables a esta ficha.'))
 body=[('heading','Comprender')]+[('text',z) for z in re.split(r'\n+',l['body']) if z.strip()]
 exercise=[('heading','Practicar'),('text',l['exercise']),('heading','Comprobar y corregir'),('text',l['diagnostic'])]
 if l['id'].startswith('C'):exercise=[] # exact EX/solution/diagnostic are already included in common body
 if style=='comparación A/B':items=graph+body+exercise+aud
 elif style=='procedimiento secuencial':items=body+exercise+graph+aud
 elif style=='taller progresivo':items=body+exercise[:2]+graph+exercise[2:]+aud
 elif style=='diagnóstico':items=body+exercise[2:]+graph+exercise[:2]+aud
 else:items=body+graph+exercise+aud
 return style,items
def make_pages(l,mode,_forced=None,_rebalance=True):
 W,H=(800,500) if mode=='TABLET' else (390,844);m=35 if mode=='TABLET' else 22
 # true full-figure width, labels not scaled. Tablet mixed two-column only for compact comparison/procedure.
 fs=13 if mode=='TABLET' else 14; tech=11 if mode=='TABLET' else 12
 r=RULES[l['id']]
 # Two column for panels whose data can fit half width; other panels use full-width graph or text.
 columns=2 if mode=='TABLET' and (r['kind'] in ['compare','route','mix','timing'] or l['id'] in ['C08']) else 1
 gap=24;cw=(W-2*m-(columns-1)*gap)/columns
 style,items=content_items(l,cw,tech)
 # all prose uses body font; each line becomes independent measurable block to permit natural pagination
 flat=[]
 for t,v in items:
  if t=='text':
   for line in wrap(v,cw,fs):flat.append(('line',line))
   flat.append(('space',7))
  elif t in ['fact','heading']:
   for line in wrap(v,cw,tech,'Bold' if t=='heading' else 'Body'):flat.append((t,line))
   if t=='heading':flat.append(('space',4))
   else:flat.append(('space',4))
  elif t=='figure':flat.append((t,v));flat.append(('space',7))
  else:flat.append((t,v))
 pages=[]
 def start():
  d=Drawing(W,H);d.add(Rect(0,0,W,H,fillColor=C['paper'],strokeColor=None));st(d,'FM1 MUSIC LAB',m,H-20,11,'teal','Bold')
  st(d,l['id']+' · '+style,m,H-40,tech,'muted')
  y=block(d,l['title'],m,H-48,W-2*m,25 if mode=='PHONE' else 26,'Title')-14
  return d,y
 def height(t,v):
  if t=='audio':
   # Measure card title, including fallback fonts, separately from fixed QR.
   return max(78,36+len(wrap(v[1],cw-80,tech))*tech*1.30)
  return {'line':fs*1.30,'heading':tech*1.35,'fact':tech*1.3,'space':v if t=='space' else 0,'figure':v.height if t=='figure' else 0}[t]
 _,top=start();cap=top-34
 # Dynamic preflight: choose minimal physical pages, then balance column/page heights.
 # It may add a column on the same page (not a page), and never scales a figure or font.
 vals=[height(*v) for v in flat];count=len(flat)
 pref=[0.]
 for v in vals:pref.append(pref[-1]+v)
 def trimmed(a,b):
  while a<b and flat[a][0]=='space':a+=1
  while b>a and flat[b-1][0]=='space':b-=1
  return a,b,pref[b]-pref[a]
 limits=[]
 for i in range(count):
  opts=[]
  for j in range(i+1,count+1):
   a,b,h=trimmed(i,j)
   if h>cap+1e-6:break
   if a<b and (j==count or flat[j-1][0]!='space' or flat[j][0]!='space'):opts.append((j,a,b,h))
  limits.append(opts)
 # Break penalty for headings, paragraph widow/orphan, and cutting before a new link.
 def break_cost(j,a,b):
  if j==count:return 0
  lft=flat[b-1][0];r=j
  while r<count and flat[r][0]=='space':r+=1
  if r==count:return 0
  rt=flat[r][0]
  if lft=='heading':return 150000
  if lft==rt and lft in ('line','fact'):
   left=0;right=0;k=b-1
   while k>=a and flat[k][0]==lft:left+=1;k-=1
   k=r
   while k<count and flat[k][0]==rt:right+=1;k+=1
   return 14000 if min(left,right)==1 else 1400
  if rt=='audio' and lft in ('heading','fact'):return 1600
  return 200
 # Minimal legal columns from graph heights; then solve exactly K column partitions.
 mincols=[10**6]*(count+1);mincols[count]=0
 for i in reversed(range(count)):
  for j,a,b,h in limits[i]:
   mincols[i]=min(mincols[i],1+mincols[j])
 if mincols[0]>=10**6:raise ValueError(('impossible block height',l['id'],mode,cap,max(vals)))
 physical=(mincols[0]+columns-1)//columns
 def solve(K):
  # Balance around mean content height; do not artificially pad.
  target=min(cap,pref[-1]/K);dp={(0,0):(0,[])}
  for step in range(K):
   for i in range(count):
    state=dp.get((step,i))
    if state is None:continue
    for j,a,b,h in limits[i]:
     if mincols[j]>K-step-1 or (j==count)!=(step==K-1):continue
     cost=state[0]+(h-target)**2+break_cost(j,a,b)
     key=(step+1,j)
     if key not in dp or cost<dp[key][0]:dp[key]=(cost,state[1]+[(a,b,h)])
  return dp.get((K,count))
 choices=[x for K in range(mincols[0],physical*columns+1) if (x:=solve(K)) is not None]
 _,parts=min(choices,key=lambda x:x[0]+(physical*columns-len(x[1]))*cap**2*.30)
 # Draw exact native vectors in the selected columns.
 for ci in range(0,len(parts),columns):
  d,top=start();links=[];audit=[];texts=[]
  for col,(a,b,used) in enumerate(parts[ci:ci+columns]):
   y=top;x=m+col*(cw+gap)
   for i in range(a,b):
    t,v=flat[i];h=vals[i]
    if t=='space':y-=h;continue
    if y-h<33.9:raise ValueError((l['id'],mode,t,h,y))
    if t=='figure':
     g=Group();g.add(v);g.translate(x,y-h);d.add(g)
    elif t=='audio':
     aid,name,url=v;Rct(d,x,y-h,cw,h,'light');st(d,aid,x+7,y-15,tech,'teal','Bold')
     block(d,name,x+7,y-21,cw-80,tech)
     q=qr.QrCodeWidget(url,barLevel='M',barBorder=4);qb=q.getBounds();g=Group();g.add(q);g.translate(x+cw-67,y-h+7);g.scale(60/(qb[2]-qb[0]),60/(qb[3]-qb[1]));d.add(g)
     links.append(dict(id=aid,url=url,rect=[x,y-h,x+cw,y]))
    else:
     size=fs if t=='line' else tech;st(d,v,x,y-size,size,'teal' if t=='heading' else 'ink','Bold' if t=='heading' else 'Body');texts.append(v)
    audit.append(dict(index=i,type=t,box=[x,y-h,x+cw,y],column=col,min_font=tech if t!='line' else fs))
    y-=h
  st(d,'Índice · '+l['id']+' · continuación' if ci else 'Índice · '+l['id'],m,18,11,'teal','Bold')
  pages.append(dict(drawing=d,links=links,items=audit,texts=texts,style=style))
 # No item lost in flow. (Only trimmed spaces are optional.)
 assert sorted(i['index'] for q in pages for i in q['items'])==[i for i,(t,v) in enumerate(flat) if t!='space']
 return pages

def registry_matrix():
 out=[]
 for l in source_lessons():
  r=RULES[l['id']];q={**l,**r,'source_text_sha256':hashlib.sha256(l['body'].encode()).hexdigest(),'graph_source':'explicit ID registry; project.json or named recipe or labelled proposal','data':r['key'],'evidence':r['audio_note'],'audio_recipes':{a:A[a]['recipe'] for a in r['audio']},'audio_sha256':{a:A[a]['mp3']['sha256'] for a in r['audio']}}
  if r['kind']=='events':q['event_groups']=groups(r['key'])
  if r['kind']=='arrangement':q['bars']=list(map(int,r['key'].split('-')))
  if r['kind']=='harmony':q['chords']=P['chords'];q['roots']=P['roots']
  if r['kind']=='mix':q['values']=P['gains_linear'] if r['key']=='gains' else P['pan']
  if l['id']=='G07-04':q['rendered_recipe']=A['AU-P2-LEAD-GATE-AB']['recipe']
  if l['id'] in DELTA:q['delta']=DELTA[l['id']]
  roles=set()
  for g in q.get('event_groups',[]):
   roles.update(e.get('role') for e in g['events'])
  role_by_id={'G05-02':['bass'],'G05-03':['bass'],'G05-04':['bass'],'G05-05':['bass'],'G08-04':['lead'],'G08-05':['pad'],'G08-06':['arp'],'G09-02':['bass'],'G09-03':['bass'],'G10-01':['lead','arp'],'G10-04':['lead','arp'],'G13-03':['bass'],'G13-04':['pad'],'G13-06':['bass','pad','lead','arp'],'G14-02':['bass'],'G16-03':['bass']}
  roles.update(role_by_id.get(l['id'],[]))
  for au in r['audio']:
   rec=A[au]['recipe'];roles.update(rec.get('roles',[]))
   if au=='AU-G-FINAL':roles.update(P['patches'])
  q['patches']={role:P['patches'][role] for role in P['patches'] if role in roles}
  q['data_source_revision']='F06 project SHA/Lesson immutable R1; proposed variants in registry'
  q['graph_id']='F07-'+l['id']
  q['audio_duration_metrics']={a:{k:A[a][k] for k in ['duration_s','peak_dbfs','rms_dbfs','frames','fs','channels']} for a in r['audio']}
  q['pending_audio_or_validation']=r['audio_note'] if r['audio_state']!='EXACT' else 'Escucha perceptiva humana pendiente; práctica externa no acreditada cuando indicada.'
  out.append(q)
 return out
def measure_lessons():
 return [
 dict(id='MED-01',ch='16',title='Medición real del proyecto',body='Pico por 96 ventanas del WAV AU-G-FINAL. 44.100 Hz, 2 canales; 92,62857 s incluida cola. Pico -6,257 dBFS y RMS global -21,692 dBFS, sin recortes; no son medidas de FM1.',exercise='Calcule pico y RMS en WAV, no MP3.',diagnostic='RMS no es LUFS.'),
 dict(id='MED-02',ch='16',title='Fundamental y parciales medidos',body='FFT de dos ventanas centrales de 0,5 s de AU-C01-B, Hann y resolución 2 Hz. A seno 220 Hz; B suma 220/440/660 Hz igualada a RMS antes del fade.',exercise='Identifique fundamental y parciales.',diagnostic='Una ventana no describe la evolución temporal.')]
def make_measure_pages(l,mode):
 old=RULES.get(l['id']);r=dict(id=l['id'],kind='compare',key='Medición real;Datos medidos',title='Evidencia F06 reutilizada',audio_state='EXACT',audio=['AU-G-FINAL' if l['id']=='MED-01' else 'AU-C01-B'],audio_note='Medición objetiva; escucha humana pendiente.')
 if l['id']=='MED-01':
  z=json.load(open(I/'MEASURED-PEAKS.json'));r['key']='peaks';r['kind']='measure'
 else:
  z=json.load(open(I/'F06-final-checks.json'))['spectrum']
  r['key']='fft';r['kind']='measure'
 RULES[l['id']]=r
 try:return make_pages(l,mode)
 finally:
  if old is None:del RULES[l['id']]
  else:RULES[l['id']]=old

from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json,hashlib,os
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'png';OUT.mkdir(exist_ok=True)
CAT=ROOT.parent/'init/F03-BIBLIOTECA/GRAPHIC-CATALOG.json'
if not CAT.exists():CAT=ROOT.parent/'F03-BIBLIOTECA/GRAPHIC-CATALOG.json'
G={x['id']:x for x in json.loads(CAT.read_text())['graphics']}
C={'paper':'#F7F5EE','white':'#FFFFFF','ink':'#172B39','muted':'#4B606A','line':'#D2D9D5','teal':'#076B65','light':'#DCECE5','blue':'#245EB4','kick':'#B4482D','bass':'#087F75','chord':'#5B4DB4','lead':'#245EB4','fx':'#946200','ochre':'#D3A54B','navy':'#203C4D','cream':'#EFE9D8'}
S=2
FONT='/usr/share/fonts/truetype/noto/'
D='/usr/share/fonts/truetype/dejavu/'
FONTS={'sans':'NotoSans-Regular.ttf','bold':'NotoSans-Bold.ttf','serif':'NotoSerif-Regular.ttf','serifbold':'NotoSerif-Bold.ttf','italic':'NotoSerif-Italic.ttf'}
FALLBACK={'sans':'DejaVuSans.ttf','bold':'DejaVuSans-Bold.ttf','serif':'DejaVuSerif.ttf','serifbold':'DejaVuSerif-Bold.ttf','italic':'DejaVuSerif-Italic.ttf'}
MAP={style:TTFont(FONT+name).getBestCmap() for style,name in FONTS.items()}
FALLMAP={style:TTFont(D+name).getBestCmap() for style,name in FALLBACK.items()}
QA=[];PAGES=[]
class Page:
 def __init__(self,num,mode):
  self.num=num;self.mode=mode;self.w,self.h=(1600,1000) if mode=='TABLET' else (780,1688)
  self.im=Image.new('RGB',(self.w*S,self.h*S),C['paper']);self.d=ImageDraw.Draw(self.im);self.bounds=[];self.fontcache={}
 def f(self,size,style,s=''):
  # Noto lacks accidentals, true minus, approximation and checks on this build.
  fallback=any(ord(c) not in MAP[style] for c in s if c not in '\n\r')
  if fallback: assert all(ord(c) in FALLMAP[style] for c in s if c not in '\n\r'),('unsupported glyph',style,s)
  key=(size,style,fallback)
  if key not in self.fontcache:self.fontcache[key]=ImageFont.truetype((D+FALLBACK[style]) if fallback else (FONT+FONTS[style]),round(size*S))
  return self.fontcache[key]
 def xy(self,x,y):return (round(x*S),round(y*S))
 def rr(self,x,y,w,h,fill,outline=None,r=0,width=1): self.d.rounded_rectangle([self.xy(x,y),self.xy(x+w,y+h)],radius=round(r*S),fill=fill,outline=outline,width=max(1,round(width*S)))
 def line(self,x,y,x2,y2,col,width=1):self.d.line([self.xy(x,y),self.xy(x2,y2)],fill=col,width=max(1,round(width*S)))
 def ell(self,x,y,w,h,fill=None,outline=None,width=1):self.d.ellipse([self.xy(x,y),self.xy(x+w,y+h)],fill=fill,outline=outline,width=max(1,round(width*S)))
 def txt(self,x,y,s,size=30,style='sans',color=None,anchor='lt'):
  f=self.f(size,style,s);self.d.text(self.xy(x,y),s,font=f,fill=color or C['ink'],anchor=anchor)
  bb=self.d.textbbox(self.xy(x,y),s,font=f,anchor=anchor);self.bounds.append((s,tuple(v/S for v in bb)))
  return (bb[3]-bb[1])/S
 def wrap(self,s,w,size,style):
  f=self.f(size,style,s);lines=[]
  for para in s.split('\n'):
   words=para.split(); row=''
   for word in words:
    trial=(row+' '+word).strip()
    if max(f.getlength(trial),self.f(size,style,trial).getlength(trial))<=w*S:row=trial
    else:
     if row:lines.append(row)
     row=word
     if f.getlength(word)>w*S:raise ValueError(('word too wide',word,w,size))
   lines.append(row)
  return lines
 def text(self,x,y,w,s,size=30,style='sans',color=None,leading=1.28,maxh=None):
  lines=self.wrap(s,w,size,style);lh=size*leading
  if maxh is not None and len(lines)*lh>maxh+1e-4:raise ValueError((self.mode,self.num,'text overflow',s[:45],len(lines)*lh,maxh))
  for i,l in enumerate(lines):self.txt(x,y+i*lh,l,size,style,color)
  return y+len(lines)*lh
 def header(self,section,title,subtitle):
  if self.mode=='TABLET':
   m=70;self.line(m,67,self.w-m,67,C['line'],2);self.txt(m,30,'FM1  MUSIC LAB',22,'bold',C['teal']);self.txt(self.w-m,30,'01  /  MELODIC TECHNO',20,'bold',C['muted'],'rt')
   self.txt(m,96,section.upper(),20,'bold',C['teal']);self.text(m,132,self.w-140,title,63,'serifbold',maxh=81);self.text(m,216,self.w-140,subtitle,26,'sans',C['muted'],maxh=36)
   self.line(m,953,self.w-m,953,C['line'],2);self.txt(m,969,'MUSIC LAB  /  MAQUETA EDITORIAL F04 · R2',16,'bold',C['muted']);self.txt(self.w-m,966,f'{self.num:02}  /  20',21,'bold',C['teal'],'rt')
  else:
   m=42;self.txt(m,30,'FM1 MUSIC LAB',25,'bold',C['teal']);self.txt(self.w-m,35,'01 / MELODIC TECHNO',19,'bold',C['muted'],'rt');self.line(m,76,self.w-m,76,C['line'],2)
   self.txt(m,100,section.upper(),21,'bold',C['teal'])
   end=self.text(m,143,self.w-2*m,title,49,'serifbold',leading=1.13,maxh=116)
   end=self.text(m,end+16,self.w-2*m,subtitle,28,'sans',C['muted'],leading=1.2,maxh=101)
   self.line(m,1615,self.w-m,1615,C['line'],2);self.txt(m,1636,'MUESTRA F04 · R2',22,'bold',C['muted']);self.txt(self.w-m,1632,f'{self.num:02} / 20',27,'bold',C['teal'],'rt')
   return end+22
 def label(self,x,y,s,color=None,size=21):self.txt(x,y,s,size,'bold',color or C['teal'])
 def block(self,x,y,w,label,body,size=30,bodycolor=None):
  self.label(x,y,label,size=size-4);return self.text(x,y+size+11,w,body,size,'sans',bodycolor,leading=1.28)
 def finish(self,name):
  for s,b in self.bounds:
   if not (b[0]>=-0.1 and b[1]>=0 and b[2]<=self.w+.1 and b[3]<=self.h+.1):raise ValueError((self.num,self.mode,'bounds',s,b))
  file=OUT/f'{self.num:02}-{name}-{self.mode}.png';self.im.save(file,optimize=True,dpi=(300,300))
  QA.append({'page':self.num,'mode':self.mode,'file':file.name,'size':[self.w*S,self.h*S],'text_boxes':len(self.bounds),'bounds':'PASS','texts':self.bounds,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
def chart_wave(p,x,y,w,h,phone=False):
 # Model of GR-001, same 20 ms window, values/palette; large source labels.
 data=G['GR-001']['data']; p.rr(x,y,w,h,C['white'],C['line'],12)
 pad=26; lab=124 if phone else 130; xx=x+lab; ww=w-lab-pad
 for i,fq in enumerate(data['freq_hz']):
  yy=y+36+i*(h-62)/2;hh=(h-99)/2
  p.txt(x+pad,yy+11,f'{fq} Hz',26,'bold',C['bass'] if i==0 else C['lead'])
  p.txt(x+pad,yy+43,f'T = {int(1000/fq)} ms',20,'sans',C['muted'])
  # axes, exact sample positions
  for j in range(5):p.line(xx+j*ww/4,yy,xx+j*ww/4,yy+hh,C['line'],1)
  p.line(xx,yy+hh/2,xx+ww,yy+hh/2,C['line'],2)
  pts=[p.xy(xx+ww*k/400,yy+hh/2-math.sin(2*math.pi*fq*.02*k/400)*hh*.38) for k in range(401)]
  p.d.line(pts,fill=C['bass'] if i==0 else C['lead'],width=4*S)
 for j in range(5):p.txt(xx+j*ww/4,y+h-28,str(j*5),19,'sans',C['muted'],'mt')
 p.txt(x+24,y+11,'MODELO MATEMÁTICO',18,'bold',C['muted']);p.txt(x+w-16,y+11,'t (ms)',19,'bold',C['muted'],'rt')
def rhythm_grid(p,x,y,w,h,start,end,phone=False):
 # GR-005 reflow preserves 16-step data. Accent is independent of velocity.
 tracks=G['GR-005']['data']['events']; active=[1,9]; n=end-start+1
 lab=136 if phone else 150; pad=13; cw=(w-lab-pad)/n
 rowh=(h-55)/3; p.rr(x,y,w,h,C['white'],C['line'],12)
 for j in range(n):p.txt(x+lab+(j+.5)*cw,y+12,str(start+j),23 if phone else 24,'bold',C['muted'],'mt')
 for i,e in enumerate(tracks):
  yy=y+49+i*rowh;name=e['role']; co=C['fx'] if name=='HAT' else C['kick']
  p.txt(x+20,yy+rowh*.14,name,25,'bold',co)
  for j in range(n):
   step=start+j; xx=x+lab+j*cw;hit=step in e['steps']
   p.rr(xx+3,yy,cw-6,rowh-7,co if hit else C['paper'],C['line'],5)
   if hit:
    p.txt(xx+cw/2,yy+3,str(e['velocity']),24 if phone else 25,'bold',C['white'],'mt')
    p.line(xx+7,yy+rowh-14,xx+7+(cw-14)*.5,yy+rowh-14,C['white'],4)
    if name=='KICK' and step in active:p.ell(xx+6,yy+6,8,8,C['white'])
def env(p,x,y,w,h):
 # GR-015 normalized ADSR model, adapted to patch values.
 p.rr(x,y,w,h,C['white'],C['line'],12);p.txt(x+20,y+13,'ENVOLVENTE DE AMPLITUD · ESQUEMA',21,'bold',C['teal'])
 x0=x+42; x1=x+w-32; y0=y+h-55;top=y+75
 X=lambda v:x0+(x1-x0)*v/179;Y=lambda v:y0-v*(y0-top)
 p.line(x0,y0,x1,y0,C['muted'],2);p.line(x0,top,x0,y0,C['muted'],2)
 for t in (95,119,179):p.line(X(t),top,X(t),y0,C['line'],1)
 pts=[(0,0),(5,1),(95,.35),(119,.35),(179,0)]
 p.d.line([p.xy(X(t),Y(v)) for t,v in pts],fill=C['bass'],width=5*S,joint='curve')
 for t,label in [(0,'0'),(95,'95'),(119,'119'),(179,'179')]:p.txt(X(t),y0+12,label,20,'sans',C['muted'],'mt')
 p.txt(x0-10,top-5,'1',18,'sans',C['muted'],'rt');p.txt(x0-10,Y(.35)-8,'0,35',16,'sans',C['muted'],'rt')
 p.txt(x+20,y+42,'A 5 ms · D 90 ms',19,'sans',C['muted']);p.txt((X(95)+X(119))/2,Y(.35)-35,'S 0,35',19,'bold',C['bass'],'mt');p.txt((X(119)+X(179))/2,Y(.17)-40,'R 60',19,'bold',C['bass'],'mt')
 p.txt(x+w-15,y+h-20,'ms',17,'bold',C['muted'],'rt')
def chords(p,x,y,w,h,phone=False):
 data=[('01','i','Cm','C4 · E♭4 · G4','60 / 63 / 67'),('02','VI','A♭/C','C4 · E♭4 · A♭4','60 / 63 / 68'),('03','III','E♭','E♭4 · G4 · B♭4','63 / 67 / 70'),('04','VII','B♭/D','D4 · F4 · B♭4','62 / 65 / 70')]
 if not phone:
  gap=16;cw=(w-3*gap)/4
  for i,(b,deg,ch,notes,nums) in enumerate(data):
   xx=x+i*(cw+gap);p.rr(xx,y,cw,h,C['white'],C['line'],10)
   p.txt(xx+20,y+18,'COMPÁS '+b,19,'bold',C['muted']);p.txt(xx+cw-20,y+18,deg,22,'bold',C['chord'],'rt')
   p.txt(xx+20,y+58,ch,48,'serifbold',C['chord']);p.txt(xx+20,y+124,notes,26,'bold',C['ink'])
   p.txt(xx+20,y+165,'MIDI '+nums,20,'sans',C['muted'])
   p.line(xx+20,y+h-30,xx+cw-20,y+h-30,C['chord'],5)
 else:
  gap=11;rh=(h-3*gap)/4
  for i,(b,deg,ch,notes,nums) in enumerate(data):
   yy=y+i*(rh+gap);p.rr(x,yy,w,rh,C['white'],C['line'],10)
   p.txt(x+16,yy+15,b,22,'bold',C['muted']);p.txt(x+75,yy+10,ch,34,'serifbold',C['chord']);p.txt(x+75,yy+49,deg,22,'bold',C['chord'])
   p.txt(x+255,yy+14,notes,27,'bold',C['ink']);p.txt(x+255,yy+51,'MIDI '+nums,23,'sans',C['muted'])
def arrangement(p,x,y,w,h,phone=False):
 # GR-024 adapted to eight bars. 'yes' each track present; preserve exact states
 names=[('KICK/CLAP',C['kick'],[1]*8),('HAT',C['fx'],[1]*8),('BAJO',C['bass'],[0,0,1,1,1,1,1,1]),('ACORDES',C['chord'],[0,0,0,0,1,1,1,1])]
 lab=150 if phone else 178;pad=12;cw=(w-lab-pad)/8;rh=(h-48)/4
 p.rr(x,y,w,h,C['white'],C['line'],10)
 for j in range(8):p.txt(x+lab+(j+.5)*cw,y+14,str(j+1),23,'bold',C['muted'],'mt')
 for i,(name,co,vals) in enumerate(names):
  yy=y+47+i*rh;p.txt(x+15,yy+10,name,21 if phone else 24,'bold',co)
  for j,v in enumerate(vals):
   xx=x+lab+j*cw;p.rr(xx+3,yy,cw-6,rh-7,co if v else C['paper'],C['line'],4)
   if v:p.txt(xx+cw/2,yy+rh*.23,'V' if (name=='HAT' and j==6) else '✓',22,'bold',C['white'],'mt')
 # Variation in bar 7
def cover(mode):
 p=Page(1,mode);m=70 if mode=='TABLET' else 42
 if mode=='TABLET':
  # Understated abstract concert poster: technical signal lines, no photographic/music source.
  p.rr(895,0,705,1000,C['navy']); p.rr(70,80,54,10,C['teal'])
  p.txt(70,111,'FM1  MUSIC LAB',24,'bold',C['teal'])
  p.txt(70,177,'VOLUMEN 01',22,'bold',C['muted'])
  p.txt(60,251,'Melodic',118,'serifbold',C['ink']);p.txt(60,388,'Techno',118,'serifbold',C['ink'])
  p.text(78,573,745,'De la primera nota a un tema completo',40,'serif',C['ink'],1.2)
  p.line(78,708,823,708,C['line'],2);p.text(78,740,725,'Teoría musical • Diseño sonoro • Producción y mezcla',27,'sans',C['muted'])
  p.txt(78,921,'MAQUETA EDITORIAL  /  F04 · R2',20,'bold',C['teal'])
  # Concentric arcs + tempo grid form decorative abstract asset
  cx,cy=1240,475
  for i in range(10):
   r=90+26*i;p.d.arc([p.xy(cx-r,cy-r),p.xy(cx+r,cy+r)],start=195+i*5,end=525-i*3,fill=C['ochre'] if i in (0,5,9) else '#7AA9A6',width=(4 if i in (0,5,9) else 2)*S)
  for i in range(13):
   x=936+i*48;p.line(x,795,x,853,'#749398',2)
   p.rr(x-5,810-(i%4)*8,10,20+(i%4)*8,C['ochre'] if i%4==0 else '#9ECCBD',None,4)
  p.txt(944,120,'RITMO  /  COLOR  /  ESPACIO',18,'bold','#DCECE5')
  p.txt(944,922,'01',57,'serifbold','#DCECE5')
 else:
  p.txt(42,40,'FM1 MUSIC LAB',29,'bold',C['teal']);p.txt(738,45,'VOL. 01',25,'bold',C['muted'],'rt');p.line(42,103,738,103,C['line'],2)
  p.txt(38,154,'Melodic',95,'serifbold',C['ink']);p.txt(38,269,'Techno',95,'serifbold',C['ink'])
  p.text(45,430,690,'De la primera nota a un tema completo',41,'serif',C['ink'],1.22)
  p.rr(42,590,696,710,C['navy'],None,14)
  cx,cy=390,925
  for i in range(10):
   r=76+22*i;p.d.arc([p.xy(cx-r,cy-r),p.xy(cx+r,cy+r)],start=195+i*5,end=525-i*3,fill=C['ochre'] if i in (0,5,9) else '#7AA9A6',width=(4 if i in (0,5,9) else 2)*S)
  p.txt(73,621,'RITMO  /  COLOR  /  ESPACIO',21,'bold','#DCECE5')
  for i in range(13):
   x=82+i*50;p.line(x,1192,x,1250,'#749398',2);p.rr(x-5,1208-(i%4)*8,10,20+(i%4)*8,C['ochre'] if i%4==0 else '#9ECCBD',None,4)
  p.text(45,1352,680,'Teoría musical • Diseño sonoro • Producción y mezcla',31,'sans',C['muted'],1.3)
  p.line(42,1557,738,1557,C['line'],2);p.txt(42,1593,'MAQUETA EDITORIAL  /  F04 · R2',24,'bold',C['teal'])
 p.finish('PORTADA')
# actual same lesson content in both layouts
# R2 pedagogical sample: original data and recipes, no audio, no genre pilot.
# all values are didactic examples; preserve R1 colour semantics and typography.
BPM=126
BEAT=60000/BPM; STEP=BEAT/4; PAIR=2*STEP; DELAY=PAIR*.56-STEP
DIDACTIC={
 'bpm':BPM,'meter':'4/4','ppqn':960,'quarter_ticks':960,'step_ticks':240,
 'beat_ms':BEAT,'step_ms':STEP,'swing_pair_pct':56,'swing_shift_ms':DELAY,
 'swing_shift_ticks':28.8,'swing_rounded_ticks':29,'kick':[1,5,9,13],'clap':[5,13],
 'hat_A':{3:70,7:70,11:70,15:70},'hat_B':{3:70,7:50,11:70,15:70,16:42},
 'bass_exercise':[{'step':3,'note':36},{'step':7,'note':39},{'step':11,'note':43},{'step':15,'note':39}],
 'chords':[[60,63,67],[60,63,68],[63,67,70],[62,65,70]],'roots':[36,32,39,34],
 'patch':{'wave':'saw','cutoff_hz':900,'resonance_Q':.9,'attack_ms':5,'decay_ms':90,'sustain':.35,'release_ms':60,'gate_ticks':240,'velocity':86,'lfo_rate_hz':2,'lfo_depth_hz':200,'lfo_default_depth':0},
 'arrangement':{'percussion':[1,1,1,1,1,1,1,1],'bass':[0,0,1,1,1,1,1,1],'chords':[0,0,0,0,1,1,1,1],'variation_bar':7,'bass_root_per_active_bar':[36,32,36,32,39,34]}
}
# Layout: actual reflow, one content source; no shrinking below declared body.
def callout(p,x,y,w,label,body,size=29):
 lines=p.wrap(body,w-46,size,'sans');h=64+len(lines)*size*1.27
 p.rr(x,y,w,h,C['light'],None,10);p.label(x+23,y+17,label,size=23 if p.mode=='PHONE' else 21)
 p.text(x+23,y+52,w-46,body,size,leading=1.27)
 return y+h

def block2(p,x,y,w,label,body,size=31):
 p.label(x,y,label,size=24 if p.mode=='PHONE' else 22)
 return p.text(x,y+38,w,body,size,leading=1.30)+24

def panel(p,x,y,w,h,label,cap=None):
 p.rr(x,y,w,h,C['white'],C['line'],11)
 p.txt(x+22,y+15,label,22,'bold',C['teal'])
 if cap:p.txt(x+w-16,y+h-24,cap,17,'sans',C['muted'],'rt')

def plot(p,x,y,w,h,fn,co):
 pts=[p.xy(x+w*i/400,y+h/2-fn(i/400)*h*.43) for i in range(401)]
 p.line(x,y+h/2,x+w,y+h/2,C['line'],2)
 p.d.line(pts,fill=co,width=4*S,joint='curve')
def arrow(p,x,y,xx,yy,col=None,dash=False):
 col=col or C['muted']; dx=xx-x;dy=yy-y;L=math.hypot(dx,dy)
 if L<1:return
 if dash:
  for i in range(0,int(L)-12,18):
   j=min(i+10,L-12);p.line(x+dx*i/L,y+dy*i/L,x+dx*j/L,y+dy*j/L,col,3)
 else:p.line(x,y,xx,yy,col,3)
 u=dx/L;v=dy/L
 p.d.polygon([p.xy(xx,yy),p.xy(xx-14*u-7*v,yy-14*v+7*u),p.xy(xx-14*u+7*v,yy-14*v-7*u)],fill=col)

def route_map(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'RECORRIDO DE APRENDIZAJE')
 items=[('01','Oír y medir','Frec. · amplitud'),('02','Medir tiempo','Pulso · groove'),('03','Elegir notas','Escala · armonía'),('04','Diseñar sonido','OSC · ADSR · LFO'),('05','Crear arreglo','Arreglo · mezcla')]
 if phone:
  colw=(w-60)/2;rh=(h-74)/3
  for i,(n,title,sub) in enumerate(items):
   xx=x+22+(i%2)*(colw+16);yy=y+59+(i//2)*rh;p.rr(xx,yy,colw,rh-14,C['paper'],C['line'],8);p.txt(xx+11,yy+9,n,25,'bold',C['teal']);p.text(xx+11,yy+43,colw-22,title,23,'bold',maxh=66);p.txt(xx+11,yy+rh-41,sub,18,'sans',C['muted'])
 else:
  gap=16;cw=(w-44-4*gap)/5
  for i,(n,title,sub) in enumerate(items):
   xx=x+22+i*(cw+gap);p.rr(xx,y+54,cw,h-80,C['paper'],C['line'],8);p.txt(xx+15,y+72,n,38,'serifbold',C['teal']);p.text(xx+15,y+127,cw-30,title,27,'bold',maxh=75);p.text(xx+15,y+h-61,cw-30,sub,20,'sans',C['muted'],maxh=46)

def timbre_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'MISMA ALTURA · ESPECTRO DIFERENTE')
 xx=x+45;ww=w-90;hh=(h-105)/2
 for j,(label,amps) in enumerate([('A · seno',[1,0,0,0,0]),('B · mezcla armónica',[1,.5,.333,.25,.2])]):
  yy=y+58+j*(hh+9);p.txt(xx,yy,label,23,'bold',C['lead'] if j==0 else C['bass'])
  axis=yy+hh-26
  for i,a in enumerate(amps):
   bx=xx+ww*(i+.28)/5;bw=ww*.105
   p.line(bx,axis,bx+bw,axis,C['line'],2)
   if a>0:p.rr(bx,axis-a*(hh-48),bw,a*(hh-48),C['lead'] if j==0 else C['bass'],None,3)
   p.txt(bx+bw/2,axis+5,str((i+1)*220),19,'sans',C['muted'],'mt')
 p.txt(x+w-15,y+h-13,'Hz · modelo',17,'bold',C['muted'],'rt')

def pulse_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'4/4 · 16 SEMICORCHEAS · 126 BPM')
 lab=22;cw=(w-44)/4;xx=x+22
 for i in range(4):
  bx=xx+i*cw;p.rr(bx+3,y+62,cw-6,64,C['teal'],None,7);p.txt(bx+cw/2,y+79,f'PULSO {i+1}',22 if phone else 25,'bold',C['white'],'mt')
  for j in range(4):
   sx=bx+j*cw/4;p.rr(sx+3,y+143,cw/4-6,60,C['light'] if j==0 else C['paper'],C['line'],5);p.txt(sx+cw/8,y+160,str(1+4*i+j),22 if phone else 27,'bold',C['teal'] if j==0 else C['ink'],'mt')
  p.txt(bx+cw/2,y+219,f'{i*BEAT:.0f} ms',22,'sans',C['muted'],'mt')
 p.txt(x+22,y+h-38,'1 pulso = 4 pasos   ·   1 compás ≈ 1.905 ms',22,'bold',C['ink'])
 # In Spanish 1.905 = thousands separator, approximate exact known.

def rhythm_all(p,x,y,w,h,phone=False):
 if phone:
  rhythm_grid(p,x,y,w,(h-15)/2,1,8,True);rhythm_grid(p,x,y+(h+15)/2,w,(h-15)/2,9,16,True)
 else:rhythm_grid(p,x,y,w,h,1,16,False)

def swing_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'REJILLA DE DOS PASOS (238,10 ms)')
 xx=x+28;ww=w-56
 for i,(name,frac,col) in enumerate([('RECTO 50 %',.5,C['lead']),('SWING 56 %',.56,C['bass'])]):
  yy=y+59+i*(h-68)/2;p.txt(xx,yy,name,23,'bold',col)
  yline=yy+50;p.line(xx,yline,xx+ww,yline,C['line'],5)
  for frac2 in (0,1):p.line(xx+ww*frac2,yline-12,xx+ww*frac2,yline+12,C['muted'],3)
  m=xx+frac*ww;p.line(m,yline-18,m,yline+18,col,6);p.ell(m-7,yline-7,14,14,col)
  p.txt(xx,yline+19,'0',20,'sans',C['muted']);p.txt(m,yline+19,f'{frac*PAIR:.2f}'.replace('.',',')+' ms',22,'bold',col,'mt');p.txt(xx+ww,yline+19,'238,10',20,'sans',C['muted'],'rt')
 
def evolution_graph(p,x,y,w,h,phone=False):
 # 2 lanes of 16 bars. Phone breaks into halves; keep value and step labels.
 panel(p,x,y,w,h,'SOLO EL HAT CAMBIA · A / B')
 laneh=74 if not phone else (h-58-2*29-18)/4
 groups=[(1,16)] if not phone else [(1,8),(9,16)]
 for gidx,(start,end) in enumerate(groups):
  count=end-start+1;lab=70;xx=x+22+lab;cw=(w-44-lab)/count;yy=y+58+gidx*((h-58)/2) if phone else y+58
  for i in range(count):p.txt(xx+(i+.5)*cw,yy,str(start+i),22,'bold',C['muted'],'mt')
  for j,(nam,vals) in enumerate([('A',DIDACTIC['hat_A']),('B',DIDACTIC['hat_B'])]):
   ry=yy+29+j*laneh;p.txt(x+28,ry+16,nam,26,'bold',C['fx'])
   for i in range(count):
    step=start+i;val=vals.get(step);sx=xx+i*cw;col=C['teal'] if j==1 and step in [7,16] else C['fx']
    p.rr(sx+3,ry,cw-6,laneh-8,col if val else C['paper'],C['line'],4)
    if val:p.txt(sx+cw/2,ry+12,str(val),25,'bold',C['white'],'mt')
 
def keyboard_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'UNA OCTAVA REAL · C4 (MIDI 60) A C5 (72)')
 white=[('C4',60),('D4',62),('E4',64),('F4',65),('G4',67),('A4',69),('B4',71),('C5',72)]
 xx=x+22;cw=(w-44)/8;top=y+60;kh=h-100
 for i,(n,m) in enumerate(white):
  sx=xx+i*cw;p.rr(sx+1,top,cw-2,kh,C['white'],C['muted'],4);p.txt(sx+cw/2,top+kh-74,n,23,'bold',C['ink'],'mt');p.txt(sx+cw/2,top+kh-40,str(m),20,'sans',C['muted'],'mt')
 for i,n,m in [(0,'C♯',61),(1,'D♯',63),(3,'F♯',66),(4,'G♯',68),(5,'A♯',70)]:
  bx=xx+(i+1)*cw-cw*.29;bw=cw*.58;p.rr(bx,top,bw,kh*.60,C['ink'],None,4);p.txt(bx+bw/2,top+26,n,18,'bold',C['white'],'mt');p.txt(bx+bw/2,top+57,str(m),16,'sans',C['white'],'mt')

def scale_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'DO MENOR NATURAL · INTERVALOS')
 notes=['C','D','E♭','F','G','A♭','B♭','C'];offs=[0,2,3,5,7,8,10,12]
 # Steps as explicit semitone numbers across note cards; use two rows phone.
 groups=[list(range(8))] if not phone else [list(range(4)),list(range(4,8))]
 for j,g in enumerate(groups):
  cw=(w-44)/len(g);xx=x+22;yy=y+61+j*147
  for i,idx in enumerate(g):
   sx=xx+i*cw;p.rr(sx+4,yy,cw-8,96,C['teal'] if idx in [0,7] else C['light'],C['line'],8)
   p.txt(sx+cw/2,yy+9,notes[idx],31,'serifbold',C['white'] if idx in [0,7] else C['ink'],'mt')
   p.txt(sx+cw/2,yy+53,'+'+str(offs[idx])+' st',22,'bold',C['white'] if idx in [0,7] else C['teal'],'mt')
  for i in range(len(g)-1):
   idx=g[i];p.txt(xx+(i+1)*cw,yy+103,str(offs[idx+1]-offs[idx]),20,'bold',C['muted'],'mt')
 p.txt(x+22,y+h-30,'Saltos: 2–1–2–2–1–2–2 semitonos.',20,'bold',C['muted'])
 
def piano_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'PIANO ROLL · EJERCICIO DE CONTRATIEMPOS')
 lab=105;xx=x+lab;ww=w-lab-24;yy=y+60;hh=h-102;rh=hh/8;sw=ww/16
 for j,n in enumerate(range(43,35,-1)):
  row=yy+j*rh;p.rr(xx,row,ww,rh,'#E5ECF3' if n%12 in [1,3,6,8,10] else C['paper'],C['line'],0)
  labname={43:'G2',42:'F♯2',41:'F2',40:'E2',39:'E♭2',38:'D2',37:'D♭2',36:'C2'}[n]
  p.txt(x+15,row+max(2,rh*.10),labname,20,'bold',C['ink'])
 for i in range(17):
  sx=xx+i*sw;p.line(sx,yy,sx,yy+hh,C['muted'] if i%4==0 else C['line'],2 if i%4==0 else 1)
 for e in DIDACTIC['bass_exercise']:
  sx=xx+(e['step']-1)*sw;row=yy+(43-e['note'])*rh
  p.rr(sx+2,row+3,sw-4,rh-6,C['bass'],None,4)
 for i in range(4):p.txt(xx+i*sw*4,y+h-27,f'{i+1}',20,'bold',C['muted'],'mt')
 p.txt(x+w-18,y+h-27,'pulso',18,'sans',C['muted'],'rt')

def voice_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'CONDUCCIÓN DE VOCES · CUATRO ACORDES')
 xx=x+55;ww=w-110;yy=y+103;hh=h-162;cxs=[xx+ww*j/3 for j in range(4)]
 names=['Cm','A♭/C','E♭','B♭/D']
 for j,n in enumerate(names):p.txt(cxs[j],y+46,n,26,'serifbold',C['chord'],'mt')
 # map midi 60–70 to y; labels above dots at shared points
 Y=lambda n:yy+hh-(n-60)*hh/10
 cols=[C['lead'],C['chord'],C['bass']]
 for v,co in enumerate(cols):
  pts=[(cxs[i],Y(DIDACTIC['chords'][i][v])) for i in range(4)]
  p.d.line([p.xy(a,b) for a,b in pts],fill=co,width=4*S)
  for a,b in pts:p.ell(a-8,b-8,16,16,co)
 # labelled numbers slightly offset, avoid overlap when close.
 for j,vals in enumerate(DIDACTIC['chords']):
  for n in vals:p.txt(cxs[j]+9 if j<3 else cxs[j]-12,Y(n)-18,str(n),19,'bold',C['ink'],'lt' if j<3 else 'rt')
 p.txt(x+22,y+h-25,'Eje vertical: altura MIDI; líneas = voz mantenida o desplazada.',18,'sans',C['muted'])

def osc_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'FORMAS DE ONDA IDEALES · MISMA FRECUENCIA')
 forms=[('SENO',lambda z:math.sin(4*math.pi*z)),('TRIÁNGULO',lambda z:2/math.pi*math.asin(math.sin(4*math.pi*z))),('CUADRADA',lambda z:1 if math.sin(4*math.pi*z)>=0 else -1),('SIERRA',lambda z:2*((z*2)%1)-1)]
 cw=(w-56)/2;rh=(h-77)/2
 for j,(name,fn) in enumerate(forms):
  sx=x+20+(j%2)*(cw+16);sy=y+58+(j//2)*rh
  p.txt(sx,sy,name,21,'bold',C['teal']);plot(p,sx+3,sy+31,cw-7,rh-45,fn,C['lead'])
 
def filter_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'PASO BAJO · MODELO DE 1 POLO (Q NO INCLUIDO)')
 xx=x+65;ww=w-91;yy=y+62;hh=h-113
 # x logarithmic 50 to 5000; y dB from 0 to -24; reference formula
 Y=lambda db: yy+(-db/24)*hh
 X=lambda f:xx+math.log10(f/50)/2*ww
 for db in (0,-6,-12,-18,-24):p.line(xx,Y(db),xx+ww,Y(db),C['line'],1);p.txt(xx-10,Y(db)-10,str(db),18,'sans',C['muted'],'rt')
 for fq in [50,100,500,1000,5000]:p.line(X(fq),yy,X(fq),yy+hh,C['line'],1);p.txt(X(fq),yy+hh+8,str(fq),18,'sans',C['muted'],'mt')
 for fc,col in [(900,C['bass']),(450,C['lead'])]:
  pts=[]
  for i in range(301):
   f=50*10**(2*i/300);db=max(-24,-10*math.log10(1+(f/fc)**2));pts.append(p.xy(X(f),Y(db)))
  p.d.line(pts,fill=col,width=4*S);p.ell(X(fc)-6,Y(-3.0103)-6,12,12,col)
 p.txt(x+25,y+h-19,'900 Hz',19,'bold',C['bass']);p.txt(x+155,y+h-19,'450 Hz',19,'bold',C['lead']);p.txt(x+w-10,y+h-19,'Hz · dB relativos',17,'sans',C['muted'],'rt')

def lfo_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'LFO · 2 Hz · CENTRO 1000 Hz')
 xx=x+90;ww=w-116;yy=y+62;hh=h-113
 for f in [800,1000,1200]:
  yp=yy+hh-(f-800)*hh/400;p.line(xx,yp,xx+ww,yp,C['line'],1);p.txt(xx-8,yp-9,str(f),20,'sans',C['muted'],'rt')
 for j in range(5):p.line(xx+ww*j/4,yy,xx+ww*j/4,yy+hh,C['line'],1);p.txt(xx+ww*j/4,yy+hh+7,f'{j*.25:g}',19,'sans',C['muted'],'mt')
 pts=[p.xy(xx+ww*i/400,yy+hh/2-math.sin(4*math.pi*i/400)*hh/2) for i in range(401)]
 p.d.line(pts,fill=C['bass'],width=4*S)
 p.txt(x+w-17,y+h-18,'s',20,'sans',C['muted'],'rt')

def signal_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'RUTA DE UN BAJO SUSTRACTIVO')
 gap=29 if phone else 62;cw=(w-44-3*gap)/4;yy=y+95;xx=x+22
 for i,(name,col) in enumerate([('OSC',C['lead']),('LPF',C['bass']),('VCA',C['bass']),('MIX',C['ink'])]):
  sx=xx+i*(cw+gap);p.rr(sx,yy,cw,83,C['paper'],col,8);p.txt(sx+cw/2,yy+25,name,25,'bold',col,'mt')
  if i<3:arrow(p,sx+cw,yy+40,sx+cw+gap-4,yy+40)
 for i,name in [(1,'LFO'),(2,'ADSR')]:
  sx=xx+i*(cw+gap);ry=yy+155;p.rr(sx,ry,cw,64,C['light'],C['line'],7);p.txt(sx+cw/2,ry+15,name,24,'bold',C['teal'],'mt');arrow(p,sx+cw/2,ry,sx+cw/2,yy+85,C['teal'],True)
 p.txt(x+22,y+h-31,'Línea sólida: audio. Discontinua: control.',22,'sans',C['muted'])

def mix_graph(p,x,y,w,h,phone=False):
 panel(p,x,y,w,h,'SUMA Y MARGEN · DOS PICOS EN FASE')
 xx=x+30;ww=w-60
 for i,(label,val,col) in enumerate([('Pista A',.4,C['kick']),('Pista B',.4,C['bass']),('Suma',.8,C['teal']),('Riesgo',1.4,C['kick'])]):
  yy=y+63+i*(h-90)/4;lab=146 if phone else 210
  p.txt(xx,yy,label,22,'bold',C['ink'])
  bw=ww-lab-54;barx=xx+lab;lim=barx+bw/1.5
  p.rr(barx,yy,bw,39,C['paper'],C['line'],4);p.rr(barx,yy,min(val/1.5,1)*bw,39,col,None,4)
  p.line(lim,yy-3,lim,yy+43,C['muted'],2);p.txt(barx+bw+48,yy+7,str(val).replace('.',','),20,'bold',C['ink'],'rt')
 p.txt(x+w-20,y+h-17,'Marca = amplitud 1,0',18,'sans',C['muted'],'rt')
# The same pedagogical content records are consumed in tablet and phone.
# No audio, no external artwork, no artist transcription.
LESSONS=[
 dict(n=2,slug='RUTA',section='INTRODUCCIÓN',title='Tu ruta de aprendizaje',sub='Un método acumulativo: comprendes, construyes, comparas y corriges.',graph='route',layout='wide',blocks=[
 ('EMPIEZA SIN EQUIPO','No necesitas conocer un sintetizador. Primero aprende a leer un pulso y una nota; después, elige cómo producir cada sonido. Un mismo patrón puede tocarse con cualquier motor compatible.'),
 ('CONSTRUYE POR CAPAS','El kick será el ancla, el hat marcará el contratiempo y el bajo ocupará los huecos. A partir de ahí, añadiremos acordes y movimientos de timbre. No cambies todas las cosas a la vez.'),
 ('VERIFICA Y MODIFICA','Cada bloque propone una variable y una prueba. La solución te permite comprobar los cálculos antes de escuchar. En el taller se reúnen las decisiones; no se exige reproducir una canción existente.')],
 note='MÉTODO / La maqueta enseña las recetas y los resultados esperados. La ejecución sonora y la producción del piloto están reservadas para F06.'),
 dict(n=3,slug='FRECUENCIA',section='01 · SONIDO',title='La frecuencia determina la altura',sub='Empieza por una onda sencilla y una medida: ciclos por segundo.',graph='freq',layout='split',blocks=[
 ('QUÉ ES UN CICLO','Imagina un columpio: volver al mismo punto y dirección completa un ciclo. Una señal de 100 Hz completa 100 ciclos en 1 segundo. Una de 200 Hz realiza el doble.'),
 ('CÓMO LEER EL GRÁFICO','El eje horizontal mide milisegundos. La misma ventana de 20 ms contiene dos ciclos a 100 Hz y cuatro a 200 Hz. El período vale T=1/f: 10 y 5 ms, respectivamente.'),
 ('QUÉ CAMBIA AL OÍR','En un seno ideal, al duplicar la frecuencia subes una octava. No estás aumentando el volumen: la amplitud de las dos ondas es la misma. Altura y nivel son conceptos separados.')],
 note='PRACTICA / Si f=250 Hz, ¿cuánto dura un ciclo? Solución: 1/250 s = 4 ms. Cuenta cinco ciclos en una ventana de 20 ms.'),
 dict(n=4,slug='TIMBRE',section='01 · SONIDO',title='Altura, volumen y color',sub='Compara dos fuentes que comparten la misma frecuencia fundamental.',graph='timbre',layout='split',blocks=[
 ('AMPLITUD','La amplitud es la magnitud de la señal, no la sonoridad percibida. Reducir el pico de 0,5 a 0,25 baja el nivel relativo unos 6 dB: 20·log10(0,5).'),
 ('TIMBRE','Piensa en una misma nota tocada por dos instrumentos: la altura puede coincidir, pero su carácter cambia con los parciales y su evolución. Un seno ideal tiene un solo componente; una mezcla armónica añade otros.'),
 ('COMPARACIÓN CONTROLADA','El dibujo contiene modelos, no espectros medidos: A tiene 220 Hz; B conserva 220 Hz y suma armónicos a 440, 660, 880 y 1100 Hz. Para escuchar timbre, compara con nivel de referencia equivalente.')],
 note='PRACTICA / No confundas “más brillante” con “más agudo”. Si sólo añades armónicos, mantienes la fundamental; si pasas de 220 a 440 Hz, cambias la altura.'),
 dict(n=5,slug='PULSO',section='02 · RITMO',title='Pulso, compás y subdivisión',sub='Usaremos 126 BPM en 4/4 como referencia didáctica, no como regla del género.',graph='pulse',layout='wide',blocks=[
 ('PULSO: TU RELOJ','Marca cuatro palmadas regulares. El BPM mide pulsos por minuto: 60 000/126 = 476,19 ms por negra. El tempo no indica cuántas notas toca cada instrumento.'),
 ('COMPÁS Y PASOS','Cuatro negras forman un compás 4/4. Si cada negra se divide en cuatro partes, aparecen 16 semicorcheas. Cada paso dura 119,05 ms; los pasos 1, 5, 9 y 13 coinciden con las negras.'),
 ('SILENCIO Y DURACIÓN','Puedes tocar, mantener o dejar silencio en cualquier paso. El patrón no tiene que llenar toda la rejilla. La longitud del compás es 1,905 s aproximadamente, independientemente de cuántas notas tenga.')],
 note='PRACTICA / Cuenta 1-e-y-a, 2-e-y-a… Marca las negras con el pie y las corcheas con la mano. No confundas el paso 5 con un quinto pulso.'),
 dict(n=6,slug='SECUENCIADOR',section='02 · RITMO',title='Programa el primer patrón',sub='Dieciséis pasos, tres pistas y tres controles que no significan lo mismo.',graph='grid',layout='wide',blocks=[
 ('1 / ANCLA EL PULSO','Kick en 1, 5, 9, 13 (velocity 100). Acentos en 1 y 9. Clap en 5 y 13 (90). No todo sintetizador separa velocity de acento: comprueba la capacidad.'),
 ('2 / DA ESPACIO AL HAT','Hat en 3, 7, 11, 15 (70). Las posiciones intermedias producen contratiempo. Mantén el kick fijo durante esta comparación. Baja la velocity del hat 7 a 50 sólo como variante posterior.'),
 ('3 / GATE NO ES VOLUMEN','Con resolución 960 PPQN, un paso equivale a 240 ticks. Gate al 50 % = 120 ticks, unos 59,52 ms. Velocity es intensidad de evento; gate es duración activa y puede ser ignorado por percusión disparada.')],
 note='VERIFICA / Número = velocity MIDI; punto = acento independiente; línea blanca = 50 % de gate. En el libro completo se contrastará la interpretación real por motor.'),
 dict(n=7,slug='SWING',section='02 · RITMO',title='Swing: retrasa sin perder el pulso',sub='Compara la colocación de la segunda semicorchea en cada pareja.',graph='swing',layout='split',blocks=[
 ('RECTO: 50 %','Dos pasos duran 238,10 ms. En una pareja recta, el segundo comienza a 119,05 ms. Ambos intervalos son iguales; el siguiente par empieza en el mismo sitio.'),
 ('SWING: 56 %','Si la segunda semicorchea empieza al 56 % de la pareja, cae a 133,33 ms. Retraso: 14,29 ms. La pareja conserva 238,10 ms; el tempo no cambia.'),
 ('DÓNDE APLICARLO','En este ejercicio mantén kick y clap en su rejilla y desplaza sólo los hats de pasos pares. Si trabajas con 960 PPQN, 56 % implica +28,8 ticks (≈29 si sólo admite enteros). Usa una convención explícita.')],
 note='PRACTICA / El ajuste no afecta a los hats de pasos impares. Para oír el cambio en F06, añade un hat de paso 16 y compara recto frente a swing sin alterar nivel ni tempo.'),
 dict(n=8,slug='EVOLUCION-RITMICA',section='02 · RITMO',title='Evoluciona sin perder el groove',sub='Una variación pequeña hace más evidente su efecto que diez cambios a la vez.',graph='evolve',layout='wide',blocks=[
 ('PATRÓN A','Conserva el hat de la pág. 06: 3, 7, 11 y 15 a velocity 70. El kick y clap siguen exactamente iguales en las dos versiones. Escucha imaginariamente la regularidad.'),
 ('PATRÓN B','Mantén 3, 11 y 15 a 70, reduce 7 a 50 y añade un hat fantasma en 16 con velocity 42. Su gate previsto es 120 ticks (aprox. 59,52 ms); si dispara una envolvente fija, no lo cortes artificialmente.'),
 ('PRUEBA UNA VARIABLE','Primero compara A con B sin swing. Después aplica el retraso de pág. 07 al paso 16, sin mover el kick; queda antes del siguiente compás. En un ciclo de 8 compases, usa B sólo en el 7 y restablece A en 8.')],
 note='DIAGNÓSTICO / Si B domina la mezcla, reduce la velocity o ganancia del hat antes de añadir más golpes. No atribuir el resultado a un motor hasta escucharlo.'),
 dict(n=9,slug='TECLADO',section='03 · NOTAS',title='Encuentra las notas en el teclado',sub='La referencia es Do4 = MIDI 60, aunque tu programa numere octavas distinto.',graph='keyboard',layout='split',blocks=[
 ('LAS TECLAS BLANCAS','Do, Re, Mi, Fa, Sol, La y Si equivalen a C, D, E, F, G, A y B. Una octava empieza de nuevo en el Do siguiente; Do4 y Do5 tienen MIDI 60 y 72.'),
 ('LAS NEGRAS','Cada paso cromático es un semitono. C♯4 y D♭4 son dos escrituras del mismo pitch MIDI 61 en temperamento igual. No hay tecla negra entre E–F ni entre B–C.'),
 ('ALTURA Y OCTAVA','Subir 12 números MIDI duplica frecuencia; bajar 12 la divide por dos. C2 = MIDI 36 y C4 = 60: dos octavas de diferencia. A4 (69) es 440 Hz como referencia de afinación.')],
 note='PRACTICA / Localiza C4 (60), E♭4 (63) y G4 (67). Entre C y E♭ hay tres semitonos; entre C y G, siete. Estas distancias construirán el acorde menor.'),
 dict(n=10,slug='ESCALA',section='03 · NOTAS',title='Construye tu escala menor',sub='Una escala es una selección de alturas; no todas las teclas son igualmente útiles en este ejercicio.',graph='scale',layout='wide',blocks=[
 ('ORDENA DESDE DO','Desde C, los desplazamientos en semitonos de menor natural son 0, 2, 3, 5, 7, 8, 10. C–D–E♭–F–G–A♭–B♭. El último C a +12 cierra la octava.'),
 ('INTERVALOS COMO DISTANCIAS','Tono = 2 semitonos; semitono = 1. La secuencia de saltos es 2–1–2–2–1–2–2. La tercera menor (3) diferencia este conjunto de la escala mayor desde Do.'),
 ('APLICACIÓN MUSICAL','Para una primera melodía o bajo, restringe las alturas al conjunto mientras exploras ritmo y duración. No confundir escala con tonalidad: el centro tonal depende también del contexto y de las resoluciones.')],
 note='PRACTICA / Transpón la fórmula a D: D–E–F–G–A–B♭–C–D. No memorices una fila: conserva las distancias.'),
 dict(n=11,slug='PIANO-ROLL',section='03 · NOTAS',title='Lee y escribe un piano roll',sub='Horizontal = tiempo; vertical = altura. Una nota larga y una nota fuerte no son lo mismo.',graph='piano',layout='split',blocks=[
 ('ALTURA Y POSICIÓN','Cada fila corresponde a un semitono; el eje horizontal divide el compás en 16 pasos. Una nota comienza donde está su borde izquierdo. Su ancho indica duración (no velocity).'),
 ('EJERCICIO DE CONTRATIEMPO','Coloca C2, E♭2, G2, E♭2 en pasos 3, 7, 11 y 15: MIDI 36, 39, 43, 39. Duración de cada evento: 240 ticks, 119,05 ms a 126 BPM. Velocity 86.'),
 ('MANTÉN HUECOS','El siguiente kick empieza dos pasos después de cada entrada del bajo (238,10 ms). Reserva el hueco; una envolvente demasiado larga puede invadirlo. En el taller volveremos a un bajo de raíces antes de añadir variantes.')],
 note='VERIFICA / Note On en ticks 480, 1440, 2400 y 3360; Note Off respectivamente 720, 1680, 2640 y 3600. El ejemplo no es transcripción de una obra.'),
 dict(n=12,slug='ACORDES',section='04 · ARMONÍA',title='De tres notas a cuatro acordes',sub='Progresión didáctica original en Do menor natural: i–VI–III–VII.',graph='chords',layout='wide',blocks=[
 ('QUÉ ES UNA TRIADA','Raíz, tercera y quinta. La triada menor está formada por 0, 3 y 7 semitonos; la mayor, 0, 4 y 7. Cm = C–E♭–G; A♭, E♭ y B♭ son triadas mayores en esta escala.'),
 ('DISPOSICIÓN E INVERSIÓN','En las tarjetas aparecen notas concretas y sus MIDI. A♭/C indica acorde A♭ con C como nota inferior; B♭/D contiene D abajo. La raíz armónica y la nota inferior del voicing pueden ser distintas.'),
 ('CONSTRUCCIÓN','Usa un acorde por compás, duración 3840 ticks a 960 PPQN. Velocity 84 de partida; no es nivel acústico medido. El bajo independiente seguirá la raíz y el sintetizador de acordes necesita al menos tres voces.')],
 note='PRACTICA / Identifica la tercera de Cm: E♭4 (63), y explica por qué C4–E♭4–A♭4 sigue perteneciendo a A♭. Cambia disposición sin cambiar las tres clases de altura.'),
 dict(n=13,slug='TRANSICIONES',section='04 · ANÁLISIS MUSICAL',title='Conecta los acordes sin saltos',sub='Analizamos el ejemplo anterior por voces, no una grabación de un artista.',graph='voice',layout='split',blocks=[
 ('QUÉ ES LA CONDUCCIÓN','Imagina tres músicos: cada uno mantiene su línea de notas. Cuando cambia el acorde, pueden conservar una altura común o moverla poco a poco. Eso reduce saltos innecesarios.'),
 ('PRIMERA TRANSICIÓN','Cm (60, 63, 67) → A♭/C (60, 63, 68): C4 y E♭4 permanecen. G4 sube un semitono a A♭4. El bajo cambia de C2 a A♭1; no debe copiar ciegamente la nota inferior del voicing.'),
 ('SEGUNDA Y TERCERA','A♭/C → E♭: se mantiene E♭ como clase/altura, aunque cambia de línea. E♭ (63, 67, 70) → B♭/D (62, 65, 70): B♭4 permanece arriba; las otras voces bajan.')],
 note='COMPARA / La parte superior mantiene continuidad pese al cambio armónico. Prueba inversión frente a posición fundamental; describe cuáles saltos cambian. Audio y escucha real pendientes.'),
 dict(n=14,slug='OSCILADORES',section='05 · SÍNTESIS',title='Elige la fuente sonora',sub='Un oscilador crea la materia prima; un filtro y una envolvente la transforman.',graph='osc',layout='wide',blocks=[
 ('SENO Y TRIÁNGULO','En el modelo ideal, el seno posee sólo fundamental. El triángulo contiene armónicos impares que caen rápidamente, por lo que suele percibirse menos áspero que otras ondas complejas.'),
 ('CUADRADA Y SIERRA','La cuadrada simétrica contiene impares; la sierra tiene armónicos pares e impares. En dispositivos digitales hay límites de ancho de banda y distintos diseños, por eso no deben confundirse con capturas reales.'),
 ('ELIGE CON INTENCIÓN','Para un bajo moldeable partimos de sierra: tenemos parciales que el filtro puede atenuar. Un seno puede servir para graves más sencillos. Mantén nota, duración y referencia de nivel al comparar.')],
 note='PRACTICA / Usa C2 (≈65,41 Hz a 440 Hz de afinación) e INIT. Selecciona sine/saw de forma alternativa. No cambies el pitch ni añadas FX. Resultado esperado, no escucha realizada.'),
 dict(n=15,slug='FILTROS',section='05 · SÍNTESIS',title='Recorta el brillo: el filtro',sub='El cutoff describe una región de transición, no una frontera de ladrillo.',graph='filter',layout='split',blocks=[
 ('COMO UN COLADOR','Un paso bajo deja pasar mejor las frecuencias inferiores y atenúa las superiores. Un paso alto funciona al revés. No elimina instantáneamente todo lo que hay tras la frecuencia de corte.'),
 ('CORTE EN HZ','El dibujo calcula la respuesta de un paso bajo de un polo: a fc la ganancia es unos −3 dB. Compara 900 y 450 Hz. Al bajar el corte, una mayor parte de los armónicos altos se atenúa. Es un modelo, no una medición.'),
 ('RESONANCIA Y Q','Q o resonancia pueden enfatizar la transición, según el diseño. Un modelo de un polo no incluye resonancia ajustable. No asumas que un valor de knob equivale a Hz o Q: verifica el manual.')],
 note='A/B / Para el bajo propone 900 Hz frente a 450 Hz. Mantén OSC, nota, ADSR y nivel de comparación. Si aparece mucha resonancia, revisa Q antes de subir el volumen.'),
 dict(n=16,slug='ADSR',section='05 · SÍNTESIS',title='Da forma a cada nota: ADSR',sub='Gate indica cuánto tiempo sostienes la tecla; la cola puede continuar después.',graph='env',layout='split',blocks=[
 ('A / ATAQUE Y D / DECAY','Ataque = tiempo para llegar al máximo. Decay = tiempo desde ese máximo al nivel de sustain. Se proponen 5 ms y 90 ms. No confundir decay de una envolvente con tempo.'),
 ('S / SUSTAIN Y R / RELEASE','Sustain es un nivel (aquí 0,35), no milisegundos. Al liberar la tecla a los 119 ms, release tarda 60 ms desde el nivel actual hasta el objetivo, en este modelo lineal.'),
 ('HUECO ENTRE KICK Y BAJO','El golpe bajo de paso 3 tiene 238,10 ms hasta el próximo kick. A+D=95 ms, gate=119 ms y release=60 ms: final nominal a 179 ms, así queda un margen ≈59 ms. El motor real puede usar otra curva.')],
 note='PRACTICA / Si release se hace 150 ms, la cola acaba nominalmente a 269 ms: supera el margen hasta el kick. Reduce el release o mueve la nota antes de cambiar la EQ.'),
 dict(n=17,slug='LFO',section='05 · SÍNTESIS',title='Mueve el timbre: LFO',sub='Modulación no es lo mismo que una secuencia ni una envolvente de nota.',graph='lfo',layout='split',blocks=[
 ('VELOCIDAD','El LFO es un oscilador de baja frecuencia usado como control. A 2 Hz completa dos ciclos en un segundo; período 0,5 s. Su salida no es automáticamente audio audible.'),
 ('PROFUNDIDAD','Modelo: cutoff medio 1000 Hz y excursión ±200 Hz. La curva oscila entre 800 y 1200 Hz. Doblar profundidad amplía la excursión; doblar la frecuencia acelera el movimiento.'),
 ('DESTINO Y SINCRONÍA','Si controlas cutoff, cambia timbre; pitch produce vibrato, y nivel produce trémolo si el motor lo permite. Sincronizar un ciclo a una negra a 126 BPM requiere 2,1 Hz, no 2 Hz exactos.')],
 note='A/B / En patch siguiente empieza con profundidad cero. Después propone ±200 Hz alrededor de 900 Hz (700–1100 Hz) si ese rango es válido. No automatices a la vez otro control.'),
 dict(n=18,slug='RUTA-SENAL',section='05 · SÍNTESIS',title='Construye el bajo desde INIT',sub='Ruta universal: audio por líneas sólidas; modulaciones por discontinuas.',graph='signal',layout='wide',blocks=[
 ('1 / FUENTE Y FILTRO','INIT sin FX ni muestras. Una sierra C2; velocity 86. LPF con cutoff 900 Hz. Q=0,9 sólo si el motor expresa Q; si no, registra el parámetro real. Señal hacia VCA y mixer.'),
 ('2 / ENVOLVENTE','A=5 ms, D=90 ms, S=0,35 y R=60 ms. Asigna ADSR a amplitud. Gate de un paso: 240 ticks, 119 ms aprox. Ajusta nivel inicial prudente y verifica ausencia de recorte.'),
 ('3 / VARIANTES CONTROLADAS','Primero LFO deshabilitado. A/B sólo cutoff (900→450 Hz). Después recupera corte 900 Hz y prueba LFO 2 Hz con ±200 Hz si está disponible. Conserva eventos y parámetros restantes.')],
 note='CRITERIO / El patch debe poder reconstruirse sin banco ni muestra. No presentamos estos números como preset FM1 verificado. Audio, niveles medidos y compatibilidad se validarán aparte.'),
 dict(n=19,slug='TALLER-ACUMULATIVO',section='06 · TALLER PRÁCTICO',title='Construye ocho compases',sub='Una sesión vacía se convierte en arreglo mediante cuatro etapas comprobables.',graph='arrange',layout='wide',blocks=[
 ('1 / COMPASES 1–2','Tempo 126, 4/4, 960 PPQN. Programa percusión de pág. 06 y duplica A. No añadas efectos ni acordes aún; verifica pasos, acentos y velocity.'),
 ('2 / COMPASES 3–4','Añade bajo desde patch pág. 18. C2 en 3, A♭1 en 4. En cada compás: pasos 3, 7, 11, 15, V86, gate 240 ticks. Mantén huecos respecto del kick.'),
 ('3 / COMPASES 5–8','Añade acordes de pág. 12, uno por compás sostenido 3840 ticks, V84. Bajo C2–A♭1–E♭2–B♭1 (36/32/39/34). En compás 7 usa hat B de pág. 08; compás 8 vuelve a A. Conserva resto.')],
 note='CHECKPOINT / Guarda una copia de cada etapa (base, bajo, armonía, variación). Debe ser reproducible por notas, posición y parámetros; no declarar ejecución de audio todavía.'),
 dict(n=20,slug='MEZCLA-Y-REVISION',section='06 · TALLER PRÁCTICO',title='Escucha el equilibrio, no el volumen',sub='Diagnostica el arreglo por capas y corrige una sola causa cada vez.',graph='mix',layout='split',blocks=[
 ('GANANCIA Y PICOS','La suma depende de fase. Dos picos de 0,4 en fase dan 0,8; todavía dentro de amplitud 1. Dos de 0,7 pueden sumar 1,4, con riesgo de clipping en salida PCM fija. Revisa el medidor, no sólo el fader.'),
 ('KICK Y BAJO','Si el bajo tapa el kick, compara ambos solos y juntos. Revisa duración de nota/release, registro y nivel antes de EQ. Si usas sidechain, kick detector y bajo señal procesada: no es otro instrumento añadido.'),
 ('EVALUACIÓN DEL TALLER','Reproduce las etapas 1–4 cuando esté autorizado, a nivel prudente. Comprueba: pulso estable, notas correctas, transición armónica, variación audible y ausencia de recorte. Guarda el cambio, conserva A y B.')],
 note='RETO / Cambia únicamente release o el hat de compás 7. Explica qué esperas, qué observarías y cómo volver al estado previo. Resultado real y audio quedan NOT_EXECUTED en F04.')
]
GRAPHS={'route':route_map,'freq':chart_wave,'timbre':timbre_graph,'pulse':pulse_graph,'grid':rhythm_all,'swing':swing_graph,'evolve':evolution_graph,'keyboard':keyboard_graph,'scale':scale_graph,'piano':piano_graph,'chords':chords,'voice':voice_graph,'osc':osc_graph,'filter':filter_graph,'env':lambda p,x,y,w,h,phone:env(p,x,y,w,h),'lfo':lfo_graph,'signal':signal_graph,'arrange':arrangement,'mix':mix_graph}
# Each graphic has separate height, phone reflow of grid/scale/chords vs wide tablet.
TGH={'route':224,'pulse':272,'grid':264,'evolve':260,'scale':232,'chords':212,'osc':315,'signal':356,'arrange':250}
PGH={'route':410,'freq':330,'timbre':355,'pulse':282,'grid':460,'swing':330,'evolve':435,'keyboard':286,'scale':370,'piano':320,'chords':385,'voice':330,'osc':360,'filter':320,'env':300,'lfo':317,'signal':356,'arrange':280,'mix':320}
SPLIT_HEIGHT={'freq':400,'timbre':432,'swing':402,'keyboard':360,'piano':410,'voice':420,'filter':390,'env':365,'lfo':375,'osc':390,'signal':395,'mix':385}
def note_parts(d):return d['note'].split(' / ',1)
def section_measure(p,w,b,size,leading=1.27):
 return 36+len(p.wrap(b,w,size,'sans'))*size*leading
def tablet(d):
 p=Page(d['n'],'TABLET');p.header(d['section'],d['title'],d['sub'])
 graph=d['graph'];gf=GRAPHS[graph]; lab,body=note_parts(d)
 # Need room for longer graphs: split layout instead of reducing type.
 layout=d['layout']
 if graph in ['osc','signal']:layout='split'
 if layout=='wide':
  size=28;gh=TGH.get(graph,260);bw=(1460-50)/3
  estimate=270+gh+21+53+max(len(p.wrap(b,bw,size,'sans'))*size*1.25 for _,b in d['blocks'])+18+64+len(p.wrap(body,1414,27,'sans'))*27*1.27
  if estimate>941:layout='split'
 if layout=='split':
  x=70;y=278;size=30;gap=16
  w=next((ww for ww in [660,700,745,785,820] if y+sum(39+len(p.wrap(b,ww,size,'sans'))*size*1.27+gap for _,b in d['blocks'])-gap<=942),820)
  rx=x+w+40;rw=1530-rx
  for label,b in d['blocks']:
   p.label(x,y,label,size=22)
   y=p.text(x,y+39,w,b,size,leading=1.27)+gap
  if y-gap>942:raise ValueError((d['n'],'tablet split paragraphs',y))
  compact=graph in ['grid','evolve','scale','chords']
  gh=({'grid':440,'evolve':425,'scale':360,'chords':385}.get(graph) if compact else SPLIT_HEIGHT.get(graph,{'pulse':278,'route':385,'arrange':305}.get(graph,400)))
  gf(p,rx,278,rw,gh,compact)
  end=callout(p,rx,278+gh+18,rw,lab,body,28)
  if end>945:raise ValueError((d['n'],'tablet split callout',end))
 else:
  gh=TGH.get(graph,260)
  # Compute before drawing: use available space, no tiny text.
  size=28;bottom=941; gx=70;gy=270;gw=1460
  gf(p,gx,gy,gw,gh,False)
  y=gy+gh+21;gap=25;bw=(gw-gap*2)/3
  ends=[]
  for i,(label,b) in enumerate(d['blocks']):
   xx=gx+i*(bw+gap);p.line(xx,y,xx+bw,y,C['teal'],3);p.text(xx,y+16,bw,label,22,'bold',C['teal'],leading=1.1,maxh=50)
   ends.append(p.text(xx,y+53,bw,b,size,leading=1.25))
  end=callout(p,70,max(ends)+18,1460,lab,body,27)
  if end>bottom:raise ValueError((d['n'],'tablet wide end',end))
 p.finish(d['slug'])

def phone(d):
 p=Page(d['n'],'PHONE');y=p.header(d['section'],d['title'],d['sub']);graph=d['graph'];gf=GRAPHS[graph];lab,body=note_parts(d);g=PGH[graph]
 blocks_h=sum(35+len(p.wrap(b,696,30,'sans'))*30*1.24+14 for _,b in d['blocks'])
 note_h=64+len(p.wrap(body,650,29,'sans'))*29*1.27
 max_g=1600-y-20-blocks_h-3-note_h
 min_g={'grid':410,'evolve':355,'signal':345,'scale':348,'chords':330,'pulse':273,'route':385,'arrange':265,'swing':300}.get(graph,270)
 g=min(g,int(max_g))
 if g<min_g:raise ValueError((d['n'],'required phone graphic',g,min_g))
 # Same text and chart data, single column phone. 30/31 logical px (15–15.5 px at 390).
 gf(p,42,y,696,g,True); y+=g+20
 for label,b in d['blocks']:
  p.text(42,y,696,label,24,'bold',C['teal'],leading=1.15,maxh=58)
  y=p.text(42,y+35,696,b,30,leading=1.24)+14
 end=callout(p,42,y+3,696,lab,body,29)
 if end>1603:raise ValueError((d['n'],'phone end',end))
 p.finish(d['slug'])
# Validate content flows 20×2 exactly. All diagrams generated from local data only.
assert len(LESSONS)==19 and [d['n'] for d in LESSONS]==list(range(2,21))
for mode in ([os.environ['MUSIC_MODE']] if os.environ.get('MUSIC_MODE') else ('TABLET','PHONE')):
 cover(mode)
 for d in LESSONS:
  try:(tablet if mode=='TABLET' else phone)(d)
  except Exception as e:
   print('LAYOUT ERROR',mode,d['n'],d['slug'],e,flush=True);raise
(ROOT/'qa').mkdir(exist_ok=True)
(ROOT/'qa'/'render-report.json').write_text(json.dumps({'pages':QA,'lessons':LESSONS,'didactic_data':DIDACTIC,'palette':C,'revision':'R2','base_init_sha256':'7a4b4d70fe52013e18b179f19316475b824b0a53179752caa5ca801663f23bcd','base_R1_sha256':'59099e4dafb7435e5550fa4349eee9590bff02ac5477ad2d2922a6078d4913b8','scope':'PNG only, F04 R2, F05 pending, NO F06/audio/PDF'},ensure_ascii=False,indent=2))
print('Rendered',len(QA),'PNG pages.')

from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json,hashlib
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
   self.line(m,953,self.w-m,953,C['line'],2);self.txt(m,969,'MUSIC LAB  /  MAQUETA EDITORIAL F04',16,'bold',C['muted']);self.txt(self.w-m,966,f'{self.num:02}  /  06',21,'bold',C['teal'],'rt')
  else:
   m=42;self.txt(m,30,'FM1 MUSIC LAB',25,'bold',C['teal']);self.txt(self.w-m,35,'01 / MELODIC TECHNO',19,'bold',C['muted'],'rt');self.line(m,76,self.w-m,76,C['line'],2)
   self.txt(m,100,section.upper(),21,'bold',C['teal'])
   end=self.text(m,143,self.w-2*m,title,49,'serifbold',leading=1.13,maxh=116)
   end=self.text(m,end+16,self.w-2*m,subtitle,28,'sans',C['muted'],leading=1.2,maxh=101)
   self.line(m,1615,self.w-m,1615,C['line'],2);self.txt(m,1636,'MUESTRA F04',22,'bold',C['muted']);self.txt(self.w-m,1632,f'{self.num:02} / 06',27,'bold',C['teal'],'rt')
   return end+22
 def label(self,x,y,s,color=None,size=21):self.txt(x,y,s,size,'bold',color or C['teal'])
 def block(self,x,y,w,label,body,size=30,bodycolor=None):
  self.label(x,y,label,size=size-4);return self.text(x,y+size+11,w,body,size,'sans',bodycolor,leading=1.28)
 def finish(self,name):
  for s,b in self.bounds:
   if not (b[0]>=-0.1 and b[1]>=0 and b[2]<=self.w+.1 and b[3]<=self.h+.1):raise ValueError((self.num,self.mode,'bounds',s,b))
  file=OUT/f'{self.num:02}-{name}-{self.mode}.png';self.im.save(file,optimize=True,dpi=(300,300))
  QA.append({'page':self.num,'mode':self.mode,'file':file.name,'size':[self.w*S,self.h*S],'text_boxes':len(self.bounds),'bounds':'PASS','sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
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
  p.txt(78,921,'MAQUETA EDITORIAL  /  F04',20,'bold',C['teal'])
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
  p.line(42,1557,738,1557,C['line'],2);p.txt(42,1593,'MAQUETA EDITORIAL  /  F04',24,'bold',C['teal'])
 p.finish('PORTADA')
# actual same lesson content in both layouts
contents={
 '2':{'subtitle':'Tres propiedades distintas que aprenderás a escuchar.',
 'blocks':[('01 · FRECUENCIA','Los Hz indican ciclos por segundo. 100 Hz tiene un período de 10 ms; 200 Hz, de 5 ms. Duplicar frecuencia sube una octava.'),('02 · AMPLITUD','La magnitud de la señal no es la sonoridad percibida. Reducir el pico a la mitad supone aproximadamente -6 dB.'),('03 · TIMBRE','Es el carácter del sonido. Dos notas con la misma frecuencia fundamental pueden tener parciales y formas de onda diferentes.')],
 'practice':'Observa las ondas: cuenta los ciclos en 20 ms. Hay dos a 100 Hz y cuatro a 200 Hz. Cambia sólo la frecuencia para distinguir altura de nivel.'},
 '3':{'subtitle':'Patrón inicial original de práctica · 126 BPM · 4/4.',
 'blocks':[('1 / ANCLA EL PULSO','Kick en pasos 1, 5, 9 y 13; acento separado en 1 y 9. Clap en 5 y 13.'),('2 / CREA CONTRATIEMPO','Hat en 3, 7, 11 y 15. Baja la velocity del paso 7 de 70 a 50 para una variación.'),('3 / CONTROLA LA DURACIÓN','Negra = 476,19 ms. Paso = 119,05 ms. Gate al 50%: unos 59,52 ms; algunos golpes de percusión lo ignoran.')],
 'legend':'Número = velocity MIDI · punto = acento · línea = gate 50% (120 ticks a 960 PPQN).'},
 '4':{'subtitle':'Un bajo desde INIT, sin efectos ni muestras. Velocity 86.',
 'recipe':[('OSC','Saw · C2 (MIDI 36)'),('Filtro','LPF · corte 900 Hz'),('Resonancia','Q 0,9 si admite Q'),('Attack','5 ms'),('Decay','90 ms'),('Sustain','0,35 (nivel)'),('Release','60 ms'),('Gate','119 ms (1 paso)')],
 'explain':'La sierra aporta armónicos; el filtro reduce brillo, y la envolvente deja margen antes del próximo kick. Los valores son didácticos, no presets verificados de un firmware.',
 'compare':'A/B: baja el corte a 450 Hz sin cambiar nota, envolvente ni nivel de referencia. Espera un timbre más oscuro; la escucha real queda para F06.'},
 '5':{'subtitle':'Una progresión de cuatro compases en Do menor natural.',
 'blocks':[('LECTURA ARMÓNICA','i–VI–III–VII: Cm, A♭, E♭, B♭. Los acordes comparten notas de la escala C–D–E♭–F–G–A♭–B♭.'),('CONDUCCIÓN DE VOCES','De C4–E♭4–G4 a C4–E♭4–A♭4 se conservan dos notas y Sol sube un semitono. El bajo cambia de raíz.'),('TENSIÓN Y RETORNO','Mantener el pulso del kick mientras cambian los acordes crea continuidad. Prueba volver a Cm tras B♭ y compara el efecto.')],
 'note':'Ejemplo armónico original de enseñanza; análisis de notas, no transcripción ni medición de una obra publicada.'},
 '6':{'subtitle':'Proyecto de ocho compases · 126 BPM · sin depender de un DAW.',
 'steps':[('01 / CREA LA BASE','Compases 1–2: programar la percusión de pág. 03.'),('02 / AÑADE BAJO','Compases 3–4: C2 (36) y A♭1 (32). Golpes en 3, 7, 11, 15; V86, gate 119 ms.'),('03 / SUMA LA ARMONÍA','Compases 5–8: acordes de pág. 05, uno por compás (V84). Bajo C2–A♭1–E♭2–B♭1 (36, 32, 39, 34).'),('04 / VARÍA Y REVISA','Compás 7: hat paso 7 de 70 a 50. Compara niveles, deja margen y vuelve al patrón original en 8.')],
 'check':'Éxito: patrón reconocible, bajo separado del kick, cuatro armonías identificables y nivel sin recorte. Aún no ejecutado ni escuchado.'}
}
def fundamentals(mode):
 p=Page(2,mode);d=contents['2'];y=p.header('00 · Fundamentos','El pulso del sonido',d['subtitle'])
 if mode=='TABLET':
  for i,(tag,body) in enumerate(d['blocks']):
   yy=285+i*194;p.label(70,yy,tag, size=22);p.text(70,yy+43,670,body,32,maxh=145)
  chart_wave(p,780,278,750,394)
  p.rr(780,697,750,207,C['light'],None,10);p.label(806,723,'COMPRUÉBALO',size=22);p.text(806,765,694,d['practice'],30,maxh=121)
 else:
  chart_wave(p,42,y,696,348,True); y+=377
  for tag,body in d['blocks']:
   y=p.block(42,y,696,tag,body,32)+18
  p.rr(42,y,696,185,C['light'],None,10);p.label(60,y+16,'COMPRUÉBALO',size=24);p.text(60,y+54,660,d['practice'],29,maxh=125)
  if y+185>1601:raise ValueError(('phone fundamentals',y))
 p.finish('FUNDAMENTOS')
def rhythm(mode):
 p=Page(3,mode);d=contents['3'];y=p.header('04 · Ritmo','Construye el groove',d['subtitle'])
 if mode=='TABLET':
  rhythm_grid(p,70,278,1460,290,1,16);p.text(72,586,1440,d['legend'],24,'sans',C['muted'],maxh=63)
  for i,(tag,body) in enumerate(d['blocks']):
   xx=70+i*491;p.line(xx,664,xx+450,664,C['teal'],4);p.label(xx,685,tag,size=22);p.text(xx,731,450,body,29,maxh=208)
 else:
  rhythm_grid(p,42,y,696,235,1,8,True);rhythm_grid(p,42,y+252,696,235,9,16,True)
  y+=510;y=p.text(42,y,696,d['legend'],24,'sans',C['muted'])+20
  for tag,body in d['blocks']:y=p.block(42,y,696,tag,body,30)+18
  if y>1602:raise ValueError(('phone rhythm',y))
 p.finish('RITMO')
def synth(mode):
 p=Page(4,mode);d=contents['4'];y=p.header('08 · Síntesis','Un bajo desde INIT',d['subtitle'])
 if mode=='TABLET':
  p.label(70,278,'PATCH · VALORES DE PARTIDA',size=22)
  for i,(name,val) in enumerate(d['recipe']):
   yy=320+i*57;p.line(70,yy+43,738,yy+43,C['line']);p.txt(72,yy,name,27,'bold',C['teal']);p.txt(735,yy,val,28,'sans',C['ink'],'rt')
  p.text(70,795,670,d['explain'],27,maxh=145)
  env(p,778,278,752,345);p.rr(778,651,752,253,C['light'],None,10)
  p.label(804,675,'ESCUCHA COMPARATIVA · PROPUESTA',size=21);p.text(804,719,700,d['compare'],30,maxh=167)
 else:
  p.label(42,y,'PATCH · VALORES DE PARTIDA',size=24);y+=43
  # two columns x four rows with label above value
  for i,(name,val) in enumerate(d['recipe']):
   xx=42+(i%2)*354;yy=y+(i//2)*100
   p.rr(xx,yy,342,90,C['white'],C['line'],8);p.txt(xx+14,yy+8,name.upper(),20,'bold',C['teal'])
   p.text(xx+14,yy+39,314,val,27,'bold',leading=1.13,maxh=60)
  y+=418;env(p,42,y,696,296);y+=322
  y=p.text(42,y,696,d['explain'],30)+20
  p.rr(42,y,696,212,C['light'],None,10);p.label(62,y+16,'ESCUCHA A/B · PROPUESTA',size=24);p.text(62,y+54,656,d['compare'],29,maxh=154)
  if y+212>1601:raise ValueError(('phone synth',y))
 p.finish('SINTESIS')
def analysis_page(mode):
 p=Page(5,mode);d=contents['5'];y=p.header('02 · Análisis musical','Anatomía de una frase',d['subtitle'])
 if mode=='TABLET':
  chords(p,70,278,1460,224)
  for i,(tag,body) in enumerate(d['blocks']):
   xx=70+i*491;p.line(xx,537,xx+450,537,C['chord'],4);p.label(xx,559,tag,C['chord'],22);p.text(xx,602,450,body,29,maxh=249)
  p.rr(70,858,1460,57,C['cream'],None,8);p.text(89,872,1420,d['note'],22,'sans',C['muted'],maxh=33)
 else:
  chords(p,42,y,696,403,True);y+=429
  for tag,body in d['blocks']:y=p.block(42,y,696,tag,body,30)+18
  y=p.text(42,y,696,d['note'],25,'italic',C['muted'])+10
  if y>1602:raise ValueError(('phone analysis',y))
 p.finish('ANALISIS')
def workshop(mode):
 p=Page(6,mode);d=contents['6'];y=p.header('13 · Taller práctico','De patrón a arreglo',d['subtitle'])
 if mode=='TABLET':
  for i,(tag,body) in enumerate(d['steps']):
   yy=[278,430,578,746][i];p.label(70,yy,tag,size=21);p.text(70,yy+38,680,body,29,maxh=120)
  arrangement(p,785,278,745,325);p.text(790,618,735,'✓ pista activa · V variación de hat, compás 7.',22,'sans',C['muted'],maxh=58)
  p.rr(785,692,745,212,C['light'],None,10);p.label(811,716,'CRITERIO DE ÉXITO',size=22);p.text(811,760,690,d['check'],30,maxh=141)
 else:
  arrangement(p,42,y,696,304,True);y+=320
  y=p.text(42,y,696,'✓ pista activa · V variación de hat, compás 7.',24,'sans',C['muted'])+18
  for tag,body in d['steps']:y=p.block(42,y,696,tag,body,30)+16
  p.rr(42,y,696,179,C['light'],None,10);p.label(60,y+13,'CRITERIO DE ÉXITO',size=23);p.text(60,y+49,660,d['check'],27,maxh=124)
  if y+179>1600:raise ValueError(('phone workshop',y))
 p.finish('TALLER')
for mode in ('TABLET','PHONE'):
 for f in (cover,fundamentals,rhythm,synth,analysis_page,workshop):f(mode)
(ROOT/'qa'/'render-report.json').write_text(json.dumps({'pages':QA,'content':contents,'init_sha256':'7a4b4d70fe52013e18b179f19316475b824b0a53179752caa5ca801663f23bcd','base_graphics':['GR-001','GR-005','GR-015','GR-011','GR-024'],'scope':'PNG mockups only; no PDF, no audio, no genre pilot'},ensure_ascii=False,indent=2))
print('Rendered',len(QA),'PNG pages.')

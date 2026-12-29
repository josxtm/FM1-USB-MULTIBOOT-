from pathlib import Path
from xml.sax.saxutils import escape
import json, math
ROOT=Path(__file__).parent
SVG=ROOT/'svg';SVG.mkdir(exist_ok=True)
C={'ink':'#152337','mid':'#43576C','grid':'#B9C9D8','paper':'#F8FAFC','white':'#FFFFFF','kick':'#B4482D','bass':'#087F75','chord':'#5B4DB4','lead':'#245EB4','voice':'#854D9F','fx':'#946200'}
manifest=[]
def t(x,y,s,size=22,fill=C['ink'],weight='400',anchor='start'):
 return f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(str(s))}</text>'
def rect(x,y,w,h,fill=C['white'],stroke=C['grid'],r=8):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
def line(x1,y1,x2,y2,c=C['grid'],w=2,dash=False,arrow=False):
 return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"'+(' stroke-dasharray="9 7"' if dash else '')+(' marker-end="url(#arr)"' if arrow else '')+'/>'
def circle(x,y,r,fill,stroke='none'):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>'
def poly(points,col=C['lead'],w=3):return '<polyline fill="none" stroke="'+col+'" stroke-width="'+str(w)+'" stroke-linejoin="round" stroke-linecap="round" points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+'"/>'
def plot(fn,x,y,w,h,col=C['lead'],n=220):return poly([(x+w*i/n,y+h/2-h*.43*fn(i/n)) for i in range(n+1)],col)
def box(x,y,w,h,head,sub=None,col=C['ink']):
 a=rect(x,y,w,h,C['white'],col,10)+t(x+w/2,y+35,head,22,col,'700','middle')
 if sub:a+=t(x+w/2,y+65,sub,18,C['mid'],'400','middle')
 return a
def make(id,unit,title,desc,parts,data=None):
 f=SVG/f'{id}.svg'; svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="480" viewBox="0 0 960 480" role="img" aria-labelledby="{id}-title {id}-desc"><title id="{id}-title">{escape(title)}</title><desc id="{id}-desc">{escape(desc)}</desc><defs><marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="{C["mid"]}"/></marker></defs>{rect(0,0,960,480,C["paper"],"none",0)}{t(32,38,"FM1 MUSIC LAB  /  "+id+" · "+unit,16,C["mid"],"700")}{t(32,79,title,30,C["ink"],"700")}'+''.join(parts)+line(32,425,928,425)+t(32,455,"ESQUEMA DIDÁCTICO · V1.0 · no es una medición ni captura",15,C['mid'])+'</svg>'
 f.write_text(svg);manifest.append({'id':id,'unit':unit,'title':title,'alt':desc,'classification':'ESQUEMA','file':'svg/'+f.name,'data':data or {}})
# C01
p=[t(35,128,'100 Hz',22,C['bass'],'700'),t(35,263,'200 Hz',22,C['lead'],'700')]
for y,fq,co in [(143,100,C['bass']),(278,200,C['lead'])]:
 x=165;w=720;h=105
 p += [rect(x,y,w,h),line(x,y+h/2,x+w,y+h/2),plot(lambda z:math.sin(2*math.pi*fq*.02*z),x,y,w,h,co)]
 for i in range(5):p += [line(x+i*w/4,y,x+i*w/4,y+h,C['grid'],1),t(x+i*w/4,y+h+23,str(i*5),16,C['mid'],anchor='middle')]
p+=[t(902,127,'t (ms)',18,C['mid'],anchor='end')]
make('GR-001','C01','Frecuencia y período','Dos ondas senoidales a igual amplitud, 100 Hz (2 ciclos) y 200 Hz (4 ciclos) en 20 ms.',p,{'freq_hz':[100,200],'window_ms':20})
p=[t(42,123,'Modelo armónico (magnitud relativa)',21),line(90,365,905,365,C['ink']),line(90,365,90,145,C['ink'])]
for i,(freq,mag) in enumerate([(220,1),(440,.5),(660,.333),(880,.25),(1100,.2)]):
 x=170+i*155;p += [rect(x-25,365-190*mag,50,190*mag,C['lead'],C['lead'],2),t(x,394,f'{freq}',19,C['ink'],anchor='middle'),t(x,350-190*mag,f'{mag:.2g}',18,C['lead'],anchor='middle')]
p += [t(905,414,'Hz',17,C['mid'],anchor='end'),t(105,170,'1,0',18,C['mid'])]
make('GR-002','C01','Fundamental y armónicos','Modelo ilustrativo con fundamental 220 Hz y magnitudes 1/n. No es FFT de audio medido.',p,{'fundamental_hz':220,'magnitudes':[1,.5,1/3,.25,.2]})
# C02 grid
p=[t(40,127,'4/4 a 120 BPM · 2 s por compás',23,C['ink'],'700')]
for i in range(16):
 x=60+i*52
 p += [rect(x,174,48,100,C['bass'] if i%4==0 else C['white'],C['grid'],4),t(x+24,207,i+1,19,C['white'] if i%4==0 else C['ink'],anchor='middle'),t(x+24,246,['1','e','y','a'][i%4] if i<4 else [str(i//4+1),'e','y','a'][i%4],17,C['white'] if i%4==0 else C['mid'],anchor='middle')]
for j in range(4):p += [t(60+j*208+102,307,f'Tiempo {j+1}',22,C['bass'],'700','middle'),line(60+j*208,322,60+j*208+204,322,C['bass'],3)]
p += [t(60,369,'Negra: 500 ms    ·    corchea: 250 ms    ·    semicorchea: 125 ms',21)]
make('GR-003','C02','Compás de 16 pasos','Un compás 4/4 a 120 BPM: 16 semicorcheas, pasos 1 5 9 13 coinciden con negras.',p,{'bpm':120,'meter':[4,4],'steps':16,'quarter_ms':500,'step_ms':125})
p=[t(40,130,'Una pareja de corcheas en un pulso de 500 ms',22)]
for yy,name,first in [(182,'Recto 1:1',250),(300,'Swing 2:1',500*2/3)]:
 p += [t(36,yy+40,name,20,C['ink'],'700'),rect(220,yy,660*first/500,67,C['lead'],C['lead'],4),rect(220+660*first/500,yy,660*(500-first)/500,67,C['bass'],C['bass'],4),t(220+330*first/500,yy+42,f'{first:.0f} ms',23,C['white'],'700','middle'),t(220+660*first/500+330*(500-first)/500,yy+42,f'{500-first:.0f} ms',23,C['white'],'700','middle')]
make('GR-004','C02','Recto frente a swing','Una pareja dura 500 ms; recto 250+250 ms, swing 2:1 333,3+166,7 ms.',p,{'straight_ms':[250,250],'swing_ms':[1000/3,500/3]})
# C03 grid
p=[]; x0=158; w=47; tracks=[('KICK',C['kick'],100,[1,5,9,13]),('CLAP',C['kick'],90,[5,13]),('HAT',C['fx'],70,[3,7,11,15])]
for i in range(16): p += [t(x0+i*w+21,123,i+1,17,anchor='middle')]
for j,(name,co,vel,hits) in enumerate(tracks):
 yy=142+j*75;p += [t(35,yy+32,name,20,co,'700')]
 for i in range(16):
  active=i+1 in hits;x=x0+i*w
  p += [rect(x,yy,w-4,56,co if active else C['white'],C['grid'],4)]
  if active:
   if name=='KICK' and i+1 in (1,9):p += [circle(x+8,yy+9,4,C['white'])]
   p += [t(x+21,yy+29,vel,16,C['white'],'700','middle'),line(x+6,yy+44,x+6+(w-16)*.5,yy+44,C['white'],4)]
p += [t(38,380,'Número = velocity · línea blanca = gate 50% · punto = acento (kick 1/9).',18,C['mid']),t(38,405,'Percusión disparada puede ignorar gate.',18,C['mid'])]
make('GR-005','C03','Rejilla de percusión','Patrón didáctico: kick 1,5,9,13 V100; clap 5,13 V90; hat 3,7,11,15 V70. Gate 50%; acentos kick 1 y 9.',p,{'bpm':120,'accent_kick_steps':[1,9],'gate_ticks':120,'ppqn':960,'events':[{'role':n,'velocity':v,'steps':h} for n,_,v,h in tracks]})
p=[t(36,127,'4/4 · 120 BPM · 960 PPQN · eje horizontal: ticks',20)]
for i,nn in enumerate(['G4 · 67','F♯4 · 66','F4 · 65','E4 · 64','E♭4 · 63','D4 · 62','D♭4 · 61','C4 · 60']):
 y=154+i*26;p += [t(32,y+20,nn,18),rect(152,y,752,26,'#E5ECF3' if i in (1,4,6) else C['white'],C['grid'],0)]
for j in range(5):p += [line(152+j*188,154,152+j*188,364,C['mid'],2),t(152+j*188,395,j*960,17,C['mid'],anchor='middle')]
for beat,y,n in [(0,336,'C4'),(1,232,'E4'),(2,154,'G4')]:p += [rect(155+beat*188,y+3,182,20,C['lead'],C['lead'],4),t(246+beat*188,y+19,n+' · 960',15,C['white'],'700','middle')]
make('GR-006','C03','Piano roll: altura y duración','Do4, Mi4 y Sol4 durante una negra cada uno; silencio en cuarto pulso. Eje ticks.',p,{'ppqn':960,'bpm':120,'events':[{'note':n,'onset':i*960,'duration':960} for i,n in enumerate([60,64,67])]})
# keyboard
p=[t(35,128,'Do4 = MIDI 60 · La4 = 69 · Do5 = 72',23,C['ink'],'700')]
white=[('C4','Do',60),('D4','Re',62),('E4','Mi',64),('F4','Fa',65),('G4','Sol',67),('A4','La',69),('B4','Si',71),('C5','Do',72)]
x0=70;kw=102
for i,(n,es,m) in enumerate(white):
 x=x0+i*kw;p += [rect(x,145,kw-2,220,C['white'],C['ink'],5),t(x+kw/2,314,n,22,C['ink'],'700','middle'),t(x+kw/2,340,es+' · '+str(m),17,C['mid'],anchor='middle')]
for i,n,m in [(0,'C♯',61),(1,'D♯',63),(3,'F♯',66),(4,'G♯',68),(5,'A♯',70)]:
 x=x0+(i+1)*kw-30;p += [rect(x,145,60,130,C['ink'],C['ink'],4),t(x+30,203,n,19,C['white'],'700','middle'),t(x+30,232,m,16,C['white'],anchor='middle')]
p += [t(35,402,'Sin tecla negra entre E–F ni B–C. ♯/♭ enarmónicos según contexto.',20,C['mid'])]
make('GR-007','C04','Teclado: una octava exacta','Disposición real de teclado C4–C5, 8 blancas y 5 negras, notas MIDI 60–72.',p,{'white_midi':[60,62,64,65,67,69,71,72],'black_midi':[61,63,66,68,70]})
p=[t(40,126,'Desde C4 (0): distancias en semitonos',22)]
names=['0','m2','M2','m3','M3','P4','TT','P5','m6','M6','m7','M7','8ª']
for i,nn in enumerate(names):
 x=42+i*68; p += [rect(x,165,64,72,C['bass'] if i in (0,7,12) else C['white'],C['grid'],5),t(x+32,193,i,20,C['white'] if i in (0,7,12) else C['mid'],anchor='middle'),t(x+32,225,nn,21,C['white'] if i in (0,7,12) else C['ink'],'700','middle')]
p += [box(60,278,250,86,'m3 = 3','tercera menor',C['chord']),box(355,278,250,86,'M3 = 4','tercera mayor',C['chord']),box(650,278,250,86,'P5 = 7','quinta justa',C['bass'])]
make('GR-008','C04','Intervalos cromáticos','Cero a doce semitonos; m menor, M mayor, P justo, TT tritono, 8ª octava.',p,{'semitones':list(range(13))})
p=[];classes=['C','C♯','D','E♭','E','F','F♯','G','A♭','A','B♭','B','C']; minor=['A','B♭','B','C','C♯','D','E♭','E','F','F♯','G','G♯','A']; patterns=[('C mayor',classes,[0,2,4,5,7,9,11,12]),('A menor natural',minor,[0,2,3,5,7,8,10,12])]
for j,(label,notes,idxs) in enumerate(patterns):
 y=122+j*132;p+=[t(35,y+21,label,22,C['ink'],'700')]
 for i,n in enumerate(notes):
  x=40+i*68; yes=i in idxs;p += [rect(x,y+31,64,55,C['bass'] if yes else C['white'],C['grid'],4),t(x+32,y+64,n,20,C['white'] if yes else C['mid'],'700','middle'),t(x+32,y+108,i,16,C['mid'],anchor='middle')]
make('GR-009','C04','Mayor y menor natural','Dos escalas en semitonos desde la raíz; celdas coloreadas indican pertenencia.',p,{'major':[0,2,4,5,7,9,11,12],'minor':[0,2,3,5,7,8,10,12]})
# C05
p=[box(40,120,420,82,'C mayor','0 · 4 · 7',C['chord']),box(500,120,420,82,'C menor','0 · 3 · 7',C['chord'])]
for j,items in enumerate([[('G4',67),('E4',64),('C4',60)],[('G4',67),('E♭4',63),('C4',60)]]):
 for k,(n,m) in enumerate(items):
  x=65+460*j;y=216+k*57;p += [rect(x,y,370,48,C['chord'] if k==1 else C['white'],C['chord'],5),t(x+20,y+31,n+' · MIDI '+str(m),22,C['white'] if k==1 else C['ink'],'700')]
make('GR-010','C05','Triadas mayor y menor','Comparación de C4 E4 G4 y C4 Eb4 G4; cambia tercera, raíz/quinta iguales.',p,{'major_midi':[60,64,67],'minor_midi':[60,63,67]})
p=[t(35,133,'Acordes por compás · ejercicio armónico básico',22)]
for i,(n,ns) in enumerate([('I · C','C E G'),('vi · Am','A C E'),('IV · F','F A C'),('V · G','G B D')]):
 x=40+i*223;p += [rect(x,166,210,157,C['chord'],C['chord'],8),t(x+105,205,'Compás '+str(i+1),19,C['white'],anchor='middle'),t(x+105,251,n,29,C['white'],'700','middle'),t(x+105,290,ns,23,C['white'],anchor='middle')]
p += [t(35,376,'Arpegio: notas del acorde sucesivas, no necesariamente todas simultáneas.',21)]
make('GR-011','C05','Progresión e idea de arpegio','Ejercicio de armonía sin melodía de referencia: I vi IV V en Do mayor, un compás cada acorde.',p,{'key':'C major','degrees':['I','vi','IV','V'],'bars':4})
# C06
p=[]
for j,(nm,fn) in enumerate([('Seno',lambda z:math.sin(4*math.pi*z)),('Triángulo',lambda z:2/math.pi*math.asin(math.sin(4*math.pi*z))),('Cuadrada',lambda z:1 if math.sin(4*math.pi*z)>=0 else -1),('Diente de sierra',lambda z:2*((z*2)%1)-1)]):
 x=48+(j%2)*452;y=123+(j//2)*148
 p += [t(x,y+21,nm,21,C['ink'],'700'),rect(x,y+36,414,91),line(x,y+81,x+414,y+81),plot(fn,x+4,y+38,406,86,C['lead'])]
make('GR-012','C06','Cuatro ondas ideales','Formas matemáticas esquemáticas, dos ciclos cada una; no capturas ni espectros medidos.',p)
p=[]
for j,(tag,blocks) in enumerate([('Sustractiva',['OSC','Filtro','VCA']),('FM/PM',['Modulador','Portadora','Salida']),('Wavetable',['Tabla','Interpolación','Salida'])]):
 y=132+j*92;p += [t(35,y+29,tag,20,C['ink'],'700')]
 for i,n in enumerate(blocks):
  x=245+i*225;p += [box(x,y,190,57,n,None,C['lead'])]
  if i<2:p += [line(x+190,y+29,x+220,y+29,C['mid'],3,dash=(tag=='FM/PM' and i==0),arrow=True)]
p += [t(35,415,'Flecha discontinua = modulación; sólida = ruta de señal.',17,C['mid'])]
make('GR-013','C06','Familias de síntesis','Rutas conceptuales sustractiva, FM/PM y wavetable. Modulador controla portadora; no modelo de firmware.',p)
# C07
p=[t(37,130,'Respuesta cualitativa · eje de frecuencia relativo (no medida)',22)]
x0=130;y0=345;w=740;h=170;p += [line(x0,y0,x0+w,y0,C['ink']),line(x0,y0,x0,y0-h,C['ink']),t(x0,365,'grave',18),t(x0+w,365,'agudo',18,anchor='end')]
for nm,co,fn in [('LPF',C['bass'],lambda a:1/(1+math.exp((a-.55)*13))),('HPF',C['lead'],lambda a:1/(1+math.exp(-((a-.55)*13)))),('BPF',C['chord'],lambda a:math.exp(-((a-.55)/.18)**2))]:
 p += [poly([(x0+i*w/120,y0-h*fn(i/120)) for i in range(121)],co,4)]
for i,(nm,co) in enumerate([('LPF',C['bass']),('HPF',C['lead']),('BPF',C['chord'])]):p += [line(130+i*230,397,170+i*230,397,co,5),t(180+i*230,404,nm,20,co,'700')]
make('GR-014','C07','Filtros: corte conceptual','Curvas cualitativas LPF, HPF y BPF; no respuesta medida, eje relativo.',p)
p=[t(35,124,'A=50ms · D=100ms · S=0,60 · Note Off=500ms · R=200ms',21,C['ink'],'700')]
x0=95;y0=347;ww=790;hh=170;X=lambda ms:x0+ms*ww/700;Y=lambda v:y0-v*hh
p += [line(x0,y0,X(700),y0,C['ink']),line(x0,y0,x0,Y(1),C['ink']),poly([(X(0),Y(0)),(X(50),Y(1)),(X(150),Y(.6)),(X(500),Y(.6)),(X(700),Y(0))],C['bass'],5)]
for ms in [0,50,150,500,700]:p += [line(X(ms),Y(1),X(ms),y0,C['grid'],1,True),t(X(ms),y0+27,ms,18,C['mid'],anchor='middle')]
p += [t(x0-10,Y(1)+6,'1',17,C['mid'],anchor='end'),t(x0-10,Y(.6)+6,'0,6',17,C['mid'],anchor='end'),t(148,162,'A',19,C['bass'],'700'),t(222,204,'D',19,C['bass'],'700'),t(448,224,'S (nivel)',22,C['bass'],'700'),t(752,266,'R',22,C['bass'],'700'),t(884,398,'ms',18,C['mid'],anchor='end')]
make('GR-015','C07','Envolvente ADSR lineal','Ataque 50, decay 100, sustain 0.6, cierre del gate 500, release 200, total nominal 700ms.',p,{'A_ms':50,'D_ms':100,'S':.6,'off_ms':500,'R_ms':200})
# C08
p=[t(35,124,'Destino modelo: 1000 Hz ± 200 Hz; velocidad LFO 2 Hz',22)]
x0=135;y=146;w=730;h=210;p+=[rect(x0,y,w,h),plot(lambda z:math.sin(4*math.pi*z),x0,y,w,h,C['lead'])]
for gy,label in [(y+h*.07,'1200'),(y+h/2,'1000'),(y+h*.93,'800')]:p += [t(117,gy+6,label,18,C['mid'],anchor='end'),line(x0,gy,x0+w,gy,C['grid'],1,True)]
for i in range(5):p += [line(x0+i*w/4,y,x0+i*w/4,y+h,C['grid'],1),t(x0+i*w/4,y+h+28,f'{i*.25:g}',17,C['mid'],anchor='middle')]
p += [t(880,404,'s',19,C['mid']),t(38,384,'Hz',17,C['mid'])]
make('GR-016','C08','LFO: profundidad y velocidad','Dos ciclos por segundo, centro hipotético 1000 Hz, excursión ±200 Hz.',p,{'rate_hz':2,'center_hz':1000,'depth_hz':200,'window_s':1})
p=[box(45,180,236,96,'FUENTE','LFO · 2 Hz',C['lead']),box(360,180,236,96,'PROFUNDIDAD','±200 Hz',C['chord']),box(675,180,236,96,'DESTINO','cutoff 1000 Hz',C['bass']),line(281,228,360,228,C['mid'],3,True,True),line(596,228,675,228,C['mid'],3,True,True),t(478,335,'Control (discontinuo) · audio no atraviesa esta ruta',22,C['mid'],anchor='middle')]
make('GR-017','C08','Ruta de modulación','Fuente, profundidad y destino de control, separados de ruta de audio.',p)
p=[t(40,128,'Cambios discretos por compás, no LFO autónomo',22)]
x0=130;y0=350;w=180;values=[800,1000,1200,1000];Y=lambda n:y0-(n-600)*.28
for j,v in enumerate(values):
 y=Y(v);p += [rect(x0+j*w,148,w,205,C['white'],C['grid'],0),line(x0+j*w,y,x0+(j+1)*w,y,C['lead'],4),t(x0+j*w+w/2,y-14,f'{v} Hz',20,C['lead'],'700','middle'),t(x0+j*w+w/2,383,'C'+str(j+1),20,anchor='middle')]
for j in range(3):p += [line(x0+(j+1)*w,Y(values[j]),x0+(j+1)*w,Y(values[j+1]),C['lead'],4)]
make('GR-018','C08','Automatización por compases','Ejemplo cutoff en escalones por 4 compases: 800,1000,1200,1000 Hz.',p,{'cutoff_hz':values})
# C09
p=[t(35,126,'INSERT · toda la señal pasa por el efecto',21,C['ink'],'700'),box(65,147,200,65,'Pista',None,C['lead']),box(370,147,200,65,'FX insert',None,C['fx']),box(690,147,200,65,'Bus',None,C['bass']),line(265,180,370,180,C['mid'],3,arrow=True),line(570,180,690,180,C['mid'],3,arrow=True),t(35,254,'SEND · copia hacia bus de efecto y retorno',21,C['ink'],'700'),box(65,278,200,62,'Pista',None,C['lead']),box(370,345,200,62,'FX return',None,C['fx']),box(690,278,200,62,'Bus suma',None,C['bass']),line(265,309,690,309,C['mid'],3,arrow=True),line(265,330,370,376,C['mid'],3,arrow=True),line(570,376,690,330,C['mid'],3,arrow=True)]
make('GR-019','C09','Insert frente a send/return','Ruta insert en serie y envío paralelo a efecto con retorno a suma.',p)
p=[t(36,127,'Modelo de eco: 250ms entre repeticiones, feedback 0,35',22)]
vals=[1,.35,.35**2,.35**3,.35**4]
for i,v in enumerate(vals):
 x=100+i*180;p += [line(x,355,x,355-v*170,C['fx'],7),circle(x,355-v*170,6,C['fx']),t(x,340-v*170,f'{v:.3g}',19,C['fx'],'700','middle'),t(x,386,str(i*250),20,C['mid'],anchor='middle')]
p += [line(72,355,880,355,C['ink']),t(890,386,'ms',18,C['mid']),t(40,408,'Magnitud relativa ideal; no audio medido.',18,C['mid'])]
make('GR-020','C09','Delay: tiempo y feedback','Impulso y cuatro repeticiones idealizadas a 250 ms, feedback 0.35.',p,{'delay_ms':250,'feedback':.35,'magnitudes':vals})
# C10
p=[t(35,127,'Controles de pista (no medidores de audio)',21)]
for i,(name,co) in enumerate([('KICK',C['kick']),('BAJO',C['bass']),('ACORDES',C['chord']),('MELODÍA',C['lead']),('FX',C['fx'])]):
 x=40+i*146;p += [rect(x,144,133,204),t(x+66,174,name,16,co,'700','middle'),line(x+26,205,x+107,205,C['grid'],3),circle(x+66,205,7,co),t(x+66,230,'Pan',17,C['mid'],anchor='middle'),line(x+66,243,x+66,320,C['grid'],5),rect(x+51,268,30,18,co,co,3),t(x+66,341,'Nivel',16,C['mid'],anchor='middle'),line(x+66,348,x+66,371,C['mid'],2)]
p += [line(106,371,690,371,C['mid'],3),box(790,225,135,86,'MASTER','bus L/R',C['ink']),line(690,371,842,310,C['mid'],3,arrow=True)]
make('GR-021','C10','Mezclador: pistas y master','Cinco controles de pista con panorámica y nivel, convergen al master; dibujo no medidor.',p)
p=[t(35,130,'EQ ilustrativo: atenuación grave y realce suave medio',22)]
x=105;y=263;w=762;p+=[line(x,y,x+w,y,C['ink']),line(x,155,x,365,C['ink']),t(88,y+6,'0',18,anchor='end'),t(88,167,'+',20,anchor='end'),t(88,365,'−',20,anchor='end')]
fn=lambda z:-.7*math.exp(-((z-.06)/.15)**2)+.55*math.exp(-((z-.52)/.13)**2)
p+=[poly([(x+w*i/150,y-115*fn(i/150)) for i in range(151)],C['bass'],4),t(x,395,'graves',20),t(x+w/2,395,'medios',20,anchor='middle'),t(x+w,395,'agudos',20,anchor='end'),t(40,170,'dB',16,C['mid'])]
make('GR-022','C10','Ecualización conceptual','Curva cualitativa ilustrativa, sin frecuencia ni ganancia medidas; etiquetas graves medios agudos.',p)
p=[box(40,151,240,83,'KICK','señal detector',C['kick']),box(40,290,240,83,'BAJO','señal audio',C['bass']),box(360,290,245,83,'Compresor','gain control',C['fx']),box(690,290,230,83,'Bus','mezcla',C['ink']),line(280,192,482,290,C['mid'],3,True,True),line(280,331,360,331,C['mid'],3,arrow=True),line(605,331,690,331,C['mid'],3,arrow=True),line(280,192,805,290,C['kick'],2,False,True),t(36,407,'Sólida = audio; discontinua = detector. El detector no se suma dentro del compresor.',17,C['mid'])]
make('GR-023','C10','Sidechain: audio y detector','Kick dispara detector compresor bajo; sus señales llegan a la mezcla por rutas separadas.',p)
p=[];rows=[('Percusión',C['kick'],[1,1,1,1]),('Bajo',C['bass'],[0,1,1,1]),('Hat variación',C['fx'],[0,0,1,0])]
for i,n in enumerate(['Intro','Añade bajo','Variación','Retorno']):p += [t(224+i*174,123,n,20,C['ink'],'700','middle'),t(224+i*174,153,'C'+str(i+1),19,C['mid'],anchor='middle')]
for j,(name,co,vals) in enumerate(rows):
 yy=174+j*70;p += [t(26,yy+35,name,16,co,'700')]
 for i,v in enumerate(vals):
  x=140+i*174;p += [rect(x,yy,166,58,co if v else C['white'],C['grid'],4),t(x+83,yy+36,'activo' if v else '—',19,C['white'] if v else C['mid'],anchor='middle')]
p += [t(38,404,'4 compases · un ejemplo básico de arreglo por capas, no una composición final.',20,C['mid'])]
make('GR-024','C10','Arreglo: 4 compases','Introducción percusión, suma bajo, variación hat, retorno. Secciones orientativas.',p,{'bars':4,'roles':{x:y for x,_,y in rows}})
assert len(manifest)==24
(ROOT/'GRAPHIC-CATALOG.json').write_text(json.dumps({'version':'1.0','palette':C,'count':len(manifest),'graphics':manifest},ensure_ascii=False,indent=2))

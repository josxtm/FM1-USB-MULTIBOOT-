from pathlib import Path
import json,re,math,hashlib,copy,html,os
from collections import defaultdict
import numpy as np
from scipy.io import wavfile
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from fontTools.ttLib import TTFont as FT
import fitz
import prepress as pp
R=Path(__file__).resolve().parents[1]; I=R/'inputs'; QA=R/'future-qa'; OUT=R/'future-out'
A={x['id']:x for x in json.load(open(I/'audio-manifest.json'))}
P=json.load(open(I/'project.json'))
C={'paper':'#F7F5EE','white':'#FFFFFF','ink':'#172B39','muted':'#4B606A','line':'#D2D9D5','teal':'#076B65','light':'#DCECE5','blue':'#245EB4','kick':'#B4482D','bass':'#087F75','chord':'#5B4DB4','lead':'#245EB4','fx':'#946200','ochre':'#D3A54B','navy':'#203C4D'}
COL={k:HexColor(v) for k,v in C.items()}
F='/usr/share/fonts/truetype/noto/'
D='/usr/share/fonts/truetype/dejavu/'
fonts={'Body':F+'NotoSans-Regular.ttf','Bold':F+'NotoSans-Bold.ttf','Title':F+'NotoSerif-Bold.ttf','Serif':F+'NotoSerif-Regular.ttf','Fallback':D+'DejaVuSans.ttf'}
for name,path in fonts.items():pdfmetrics.registerFont(TTFont(name,path))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
maps={name:FT(path).getBestCmap() for name,path in fonts.items()}
# Common exact content; preserve typography and text; substitute fallback font only for unsupported glyphs.
def safemarkup(s,font):
 s=s.replace('\n',' ').strip()
 out=''
 if font=='Body':
  segments=s.split('**')
 else:segments=[s.replace('**','')]
 for i,seg in enumerate(segments):
  if i%2:out+='<b>'
  for ch in seg:
   e=html.escape(ch)
   if ord(ch) in maps[font]:out+=e
   elif ord(ch) in maps['Fallback']:out+='<font name="Fallback">'+e+'</font>'
   else:raise ValueError(('unsupported glyph',ch,s))
  if i%2:out+='</b>'
 return out
def para(s,w,size=14,font='Body',color='ink',leading=None):
 style=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading or size*1.28,textColor=COL[color],spaceAfter=0,splitLongWords=True)
 p=Paragraph(safemarkup(s,font),style);_,h=p.wrap(w,10000);return p,h
def linewrap(s,w,size,font='Body'):
 return para(s,w,size,font)
def split_chunks(text,k):
 # Paragraph-preserving splitting at sentence boundaries or word boundaries; keeps exact token order.
 words=text.split();result=[]
 while len(words)>k:
  pivot=k
  for i in range(k,max(1,k-30),-1):
   if words[i-1].endswith(('.',':',';','?','!')):pivot=i;break
  result.append(' '.join(words[:pivot]));words=words[pivot:]
 if words:result.append(' '.join(words))
 return result
fm=json.load(open(I/'FOUNDATION-MAP.json'))
common_text=(I/'FUNDAMENTOS-COMUNES-V1.0.md').read_text()
units=re.split(r'^## (C\d\d) · ',common_text,flags=re.M)
COMMON=[]
for i in range(1,len(units),2):
 id=units[i];t,body=units[i+1].split('\n',1);body=body.split('\n## Rúbrica común')[0].strip()
 f=next(u for u in fm['units'] if u['id']==id)
 COMMON.append(dict(id=id,title=re.sub(r' \((?:página equivalente )?\d+\)$','',t),body=body,graphs=f['graphics'],audio=f['audio']))
assert len(COMMON)==10
GENRE=[];CHAPTERS={'00':'Fundamentos comunes'}
for l in (R/'src'/'genre.txt').read_text().splitlines():
 if not l:continue
 if l.startswith('#'):
  ch,title=l[1:].split('|');CHAPTERS[ch]=title;seq=0;continue
 title,g,a,b,ex,fix=l.split('|');seq+=1
 GENRE.append(dict(id='G'+ch+'-'+str(seq).zfill(2),ch=ch,title=title,graph=g,audio=[a],body=b,exercise=ex,diagnostic=fix))
assert len(CHAPTERS)==17
assert all(x in A for g in GENRE for x in g['audio'])
SOURCES=[
('SRC-01','Stephan Bodzin: Moog selektor','Resident Advisor, entrevista 2007. Testimonio de la evolución de su sonido y directo; no parámetros de obras.','https://ra.co/features/834'),
('SRC-02','Tale Of Us: This is the dream of Matteo and Carm','Resident Advisor, entrevista 2014. Describe reparto de ideas musicales y producción.','https://ra.co/features/2038'),
('SRC-03','Boris Brejcha habla de su particular forma de pinchar','Pioneer DJ, entrevista. High-tech minimal como etiqueta personal y catálogo propio.','https://blog.pioneerdj.com/es/cultura-dj-es/boris-brejcha-habla-de-su-particular-forma-de-pinchar/'),
('SRC-04','Making a Melodic Techno Track: Eternity','Aulart, temario oficial público de Matador. Capas de sintetizadores, arreglo y mezcla. No se contrató la clase.','https://www.aulart.com/masterclass/matador-making-a-melodic-techno-track-eternity/'),
('SRC-05','Melodic Techno Start to Finish & Ableton Project','Bound to Divide, capítulos publicados del tutorial (2023). Marcas editoriales: 05:20 idea inicial, 19:40 arp, 24:00 percusión, 01:03:05 arreglo, 02:10:49 nueva melodía y automatización. No se reprodujo ni extrajo material musical.','https://www.youtube.com/watch?v=Cj29ReldXkQ'),
('SRC-06','Stephan Bodzin about Production, Technology and Creativity','15 Questions, entrevista directa sobre Boavista y síntesis; no atribución de parámetros concretos.','https://www.15questions.net/interview/stephan-bodzin-about-production-technology-and-creativity/page-1/'),
('SRC-07','Fifteen Questions Interview with Tale Of Us','15 Questions, entrevista sobre timbres y arreglos.','https://15questions.net/interview/fifteen-questions-interview-tale-us/page-2/'),
('SRC-08','Get That Swing: Drum Programming Tips','Ableton, formación sobre variación de timing y swing.','https://www.ableton.com/en/blog/get-swing-drum-programming-tips/'),
('SRC-09','Sound Design and Synthesis with Drift','Ableton, actividad educativa sobre fuentes, kick, síntesis sustractiva y dinámica.','https://www.ableton.com/en/education/teaching-resources/classroom-activities/sound-design-and-synthesis-with-drift/'),
('SRC-10','FM1 MUSIC LAB V0.17, F05 y protocolo','Expediente normativo; revisión R2 aceptada como base editorial, no certificación física.','https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/290#issuecomment-8198782700'),
('SRC-11','FM1 STUDIO LAB / EMULATOR LAB','Registro de evidencias históricas; uso de capturas nativas STOCK, límites de audio.','https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276'),
('SRC-12','SEQTIK SYNC · coordinación técnica','Native synth, contratos y DSP-LAB. Compatibilidad de este MIDI/JSON con app no probada.','https://github.com/josxtm/SEQTIK-ANDROID/issues/5')]
SOURCES += [
('SRC-13','Boavista · set Cercle Piz Gloria','Marca documental Dirección 01:03:05, localización en set, no verificación de evento interno.','https://www.youtube.com/watch?v=xF_QkfZI1mM'),
('SRC-14','Space Diver · Tomorrowland 2018','Tracklist documental citado por Dirección: 13:35–18:22, intervalo de set, no máster ni cambio interno verificado.','https://www.youtube.com/watch?v=buCD-_1UPn4'),
('SRC-15','Boavista · entrevista track-by-track','Contexto de producción; no acredita cambio musical a minuto exacto.','https://www.attackmagazine.com/features/track-by-track/stephan-bodzin-boavista-track-by-track/'),
('SRC-16','Endless · Universal Music','Cruce ambient/clásica/electrónica; referencia contextual.','https://www.universalmusic.ca/2017/02/15/tale-us-announce-march-31-release-endless/'),
('SRC-17','Le Brave · Idea','Teoxane Production, 20/11/2026: drop final documentado por el sello a 02:19; no escucha nuestra. Single 3:40, enlace editorial Beatport 31066566.','https://www.beatportal.com/articles/1706194-waves-of-nostalgia-le-brave-crafts-summer-infused-cinematic-techno-on-idea'),
('SRC-18','KVNDRA · Cluster','Capítulos publicados por el artista: 01:23 kick/bajo; 22:52 arpegios; 30:58 arreglo. Tiempo de tutorial, no obra.','https://www.youtube.com/watch?v=fN5hM8Vf2m0')]
REVIEWS=[
 ('01','Identidad','Un pulso estable permite cambiar densidad, armonía o color sin confundirlos con BPM.','¿Qué cambia al quitar kick? La referencia del pulso, no el tempo.'),
 ('02','Escucha analítica','Fuentes documentales e interpretación didáctica no equivalen a medir una obra.','¿Qué anotar? Edición, tiempo verificado, capa, cambio y certeza.'),
 ('03','Roles y rutas','MIDI inicia eventos, el instrumento genera audio, la mezcla suma señales.','Si hay MIDI sin audio, verifica instrumento, VCA y ruta.'),
 ('04','Ritmo','126 BPM: 240 ticks por paso y 29 ticks de swing redondeado en pasos pares.','Paso 13 = 2880 ticks; no mueve el primer pulso.'),
 ('05','Bajo','Raíz, registro, hueco y envolvente separan bajo y kick.','119,05 ms gate +60 ms R, margen nominal aproximado 59 ms.'),
 ('06','Armonía','C menor: C D Eb F G Ab Bb; triadas con raíces e inversiones distinguibles.','Ab/C conserva Ab como raíz; C es nota más grave del voicing.'),
 ('07','Melodía y arp','Motivo breve y arpegio cíclico dejan pausas.','Cm lead MIDI 75 y 72; arp 72/75/79/72/75.'),
 ('08','Síntesis','OSC + filtro + envolvente; FM/PM cambia parciales por relación e índice.','Sustain 0,35 es nivel, no 0,35 milisegundos.'),
 ('09','Modulación','LFO cambia periódicamente; automatización sigue proyecto.','Un ciclo por compás a 126 BPM = 0,525 Hz.'),
 ('10','Efectos','Delay repite; reverb difunde; insert y envío no son idénticos.','Corchea con puntillo: 357,14 ms a 126 BPM.'),
 ('11','Mezcla','Niveles prudentes, registro y duración antes que EQ/sidechain.','Dos picos en fase de 0,7 pueden sumar 1,4 y recortar.'),
 ('12','Arreglo','Introducción, desarrollo, break, retorno y salida mediante capas.','Compás 33 empieza a 60,952 s; vuelve el kick.'),
 ('13','Taller','El proyecto original incluye 8 roles, 48 compases y 801 eventos.','El SMF guarda eventos; el JSON conserva patches, rutas y valores.'),
 ('14','Laboratorio','Compara A/B aislando una modificación y guarda el original.','Si cambias cutoff y ganancia a la vez, no puedes aislar el efecto.'),
 ('15','Anexo FM1','Native Synth para producción, emulación STOCK principalmente para visuales.','El WAV matemático del curso no es una salida de FM1 ni un preset compatible.'),
 ('16','Evaluación','Puntuación 0 sin evidencia, 1 parcial, 2 reproducible y explicado.','Si hay un problema, formula hipótesis, prueba, corrige y conserva evidencia.')
]
GLO=[line.strip('|').split('|') for line in (I/'GLOSARIO-BILINGUE.md').read_text().splitlines() if line.startswith('|')][2:]
REVIEWS=[
 ('01','Identidad','Un pulso estable permite cambiar densidad, armonía o color sin confundirlos con BPM.','¿Qué cambia al quitar kick? La referencia del pulso, no el tempo.'),
 ('02','Escucha analítica','Fuentes documentales e interpretación didáctica no equivalen a medir una obra.','¿Qué anotar? Edición, tiempo verificado, capa, cambio y certeza.'),
 ('03','Roles y rutas','MIDI inicia eventos, el instrumento genera audio, la mezcla suma señales.','Si hay MIDI sin audio, verifica instrumento, VCA y ruta.'),
 ('04','Ritmo','126 BPM: 240 ticks por paso y 29 ticks de swing redondeado en pasos pares.','Paso 13 = 2880 ticks; no mueve el primer pulso.'),
 ('05','Bajo','Raíz, registro, hueco y envolvente separan bajo y kick.','119,05 ms gate +60 ms R, margen nominal aproximado 59 ms.'),
 ('06','Armonía','C menor: C D Eb F G Ab Bb; triadas con raíces e inversiones distinguibles.','Ab/C conserva Ab como raíz; C es nota más grave del voicing.'),
 ('07','Melodía y arp','Motivo breve y arpegio cíclico dejan pausas.','Cm lead MIDI 75 y 72; arp 72/75/79/72/75.'),
 ('08','Síntesis','OSC + filtro + envolvente; FM/PM cambia parciales por relación e índice.','Sustain 0,35 es nivel, no 0,35 milisegundos.'),
 ('09','Modulación','LFO cambia periódicamente; automatización sigue proyecto.','Un ciclo por compás a 126 BPM = 0,525 Hz.'),
 ('10','Efectos','Delay repite; reverb difunde; insert y envío no son idénticos.','Corchea con puntillo: 357,14 ms a 126 BPM.'),
 ('11','Mezcla','Niveles prudentes, registro y duración antes que EQ/sidechain.','Dos picos en fase de 0,7 pueden sumar 1,4 y recortar.'),
 ('12','Arreglo','Introducción, desarrollo, break, retorno y salida mediante capas.','Compás 33 empieza a 60,952 s; vuelve el kick.'),
 ('13','Taller','El proyecto original incluye 8 roles, 48 compases y 801 eventos.','El SMF guarda eventos; el JSON conserva patches, rutas y valores.'),
 ('14','Laboratorio','Compara A/B aislando una modificación y guarda el original.','Si cambias cutoff y ganancia a la vez, no puedes aislar el efecto.'),
 ('15','Anexo FM1','Native Synth para producción, emulación STOCK principalmente para visuales.','El WAV matemático del curso no es una salida de FM1 ni un preset compatible.'),
 ('16','Evaluación','Puntuación 0 sin evidencia, 1 parcial, 2 reproducible y explicado.','Si hay un problema, formula hipótesis, prueba, corrige y conserva evidencia.')
]
GLO=[[q.strip() for q in x] for x in GLO]
def fmt(x):return f'{x:.2f}'.replace('.',',')
def get_summary():
 f=A['AU-G-FINAL'];alln=len(P['events']);return f'Render original: {alln} eventos, 48 compases, {fmt(f["duration_s"])} s con cola. WAV estéreo PCM 16 bits, 44.100 Hz. Pico {fmt(f["peak_dbfs"])} dBFS, RMS global {fmt(f["rms_dbfs"])} dBFS, {f["clipped_samples"]} muestras recortadas. Son medidas del archivo generado, no del FM1.'
# Page model. One semantic lesson may be on multiple pages. Common text never shortened.
def model(mode):
 ph=mode=='PHONE'; pages=[dict(kind='cover',id='COVER',title='Melodic Techno'),dict(kind='route',id='ROUTES',title='Cuatro rutas para aprender')]
 for k in range(2 if ph else 1):pages.append(dict(kind='toc',id='INDEX' if k==0 else 'INDEX2',title='Índice de contenidos',part=k))
 for l in pp.source_lessons():
  for j,q in enumerate(pp.make_pages(l,mode)):
   pages.append(dict(kind='prepress',id=l['id'] if j==0 else l['id']+'-F07-'+str(j+1),ch=l['ch'],title=l['title'],drawing=q['drawing'],links=q['links'],style=q['style'],audit=q['items']))
 for l in pp.measure_lessons():
  for j,q in enumerate(pp.make_measure_pages(l,mode)):
   pages.append(dict(kind='prepress',id=l['id'] if j==0 else l['id']+'-F07-'+str(j+1),ch='16',title=l['title'],drawing=q['drawing'],links=q['links'],style=q['style'],audit=q['items']))
 def grouped(items,maxn):
  n=math.ceil(len(items)/maxn)
  return [items[round(i*len(items)/n):round((i+1)*len(items)/n)] for i in range(n)]
 for j,rows in enumerate(grouped(GLO,11 if ph else 14)):
  pages.append(dict(kind='gloss',id='GLOSARIO' if j==0 else f'GLOSARIO-{j}',ch='16',title='Glosario español / inglés',rows=rows))
 for j,rows in enumerate(grouped(SOURCES,5 if ph else 4)):
  pages.append(dict(kind='sources',id='FUENTES' if j==0 else f'FUENTES-{j}',ch='16',title='Fuentes y límites de evidencia',rows=rows))
 for j,rows in enumerate(grouped(list(A.values()),6 if ph else 8)):
  pages.append(dict(kind='audindex',id='AUDIOS' if j==0 else f'AUDIOS-{j}',ch='16',title='Biblioteca de escucha original',rows=rows))
 for j,rows in enumerate(grouped(REVIEWS,6 if ph else 5)):
  pages.append(dict(kind='review',id='REPASO' if j==0 else f'REPASO-{j}',ch='16',title='Resumen y autoevaluación por capítulo',rows=rows))
 pages.append(dict(kind='terms',id='TERMS',ch='16',title='Índice temático y rutas de diagnóstico'))
 pages.append(dict(kind='end',id='FIN',ch='16',title='Tu siguiente sesión'))
 return pages
# Rendering.
def box(c,x,y,w,h,fill='white',border='line',r=6):
 c.setFillColor(COL[fill]);c.setStrokeColor(COL[border]);c.roundRect(x,y,w,h,r,fill=1,stroke=1)
def txt(c,s,x,y,w,size=14,font='Body',co='ink'):
 p,h=para(s,w,size,font,co);p.drawOn(c,x,y-h);return y-h
def label(c,s,x,y,w,size=11,co='teal'):return txt(c,s.upper(),x,y,w,size,'Bold',co)
def rline(c,x,y,x2,y2,co='line',width=1):
 c.setStrokeColor(COL[co]);c.setLineWidth(width);c.line(x,y,x2,y2)
def ellipse(c,x,y,w,h,co='teal'):
 c.setFillColor(COL[co]);c.ellipse(x,y,x+w,y+h,fill=1,stroke=0)
def qr_code(c,url,x,y,size):
 q=qr.QrCodeWidget(url,barLevel='M',barBorder=4);b=q.getBounds();d=Drawing(size,size,transform=[size/(b[2]-b[0]),0,0,size/(b[3]-b[1]),0,0]);d.add(q);renderPDF.draw(d,c,x,y)
def text_block(c,x,y,w,title,body,size=14,fill=None):
 if fill:
  _,h=para(body,w-20,size)
  box(c,x,y-h-40,w,h+40,fill,'line')
  label(c,title,x+10,y-9,w-20,10)
  txt(c,body,x+10,y-24,w-20,size)
  return y-h-48
 y=label(c,title,x,y,w,10)-5
 return txt(c,body,x,y,w,size)-11
def header(c,p,W,H,n,total,mode):
 m=35 if mode=='TABLET' else 22
 c.setFillColor(COL['paper']);c.rect(0,0,W,H,fill=1,stroke=0)
 txt(c,'FM1 MUSIC LAB',m,H-16,W/2,10,'Bold','teal')
 txt(c,'01 / MELODIC TECHNO',W-158-m,H-17,158,9,'Bold','muted');rline(c,m,H-35,W-m,H-35)
 rline(c,m,25,W-m,25)
 txt(c,'ÍNDICE  •  '+p['id'],m,19,W-2*m-80,9,'Bold','teal')
 c.linkRect('', 'INDEX',(m,5,m+65,23),relative=0,thickness=0)
 txt(c,f'{n:03} / {total:03}',W-m-72,19,72,9,'Bold','muted')
 return m,H-45
def cover(c,W,H,mode):
 c.setFillColor(COL['paper']);c.rect(0,0,W,H,fill=1,stroke=0)
 ph=mode=='PHONE';m=24 if ph else 40
 txt(c,'FM1 MUSIC LAB  /  VOLUMEN 01',m,H-34,W-2*m,13,'Bold','teal')
 if ph:
  y=txt(c,'Melodic Techno',m,H-90,W-2*m,45,'Title')-14
  txt(c,'De la primera nota a un tema completo',m,y,W-2*m,20,'Serif')
  xx=m; yy=188;ww=W-2*m;hh=315
 else:
  y=txt(c,'Melodic',m,H-110,W*.49,56,'Title');y=txt(c,'Techno',m,y+4,W*.49,56,'Title')-18
  txt(c,'De la primera nota a un tema completo',m,y,W*.48,22,'Serif');xx=W*.56;yy=0;ww=W*.44;hh=H
 c.setFillColor(COL['navy']);c.rect(xx,yy,ww,hh,fill=1,stroke=0)
 cx=xx+ww*.54;cy=yy+hh*.50
 for j in range(1,12):
  r=min(ww,hh)*(.035+j*.034);c.setStrokeColor(COL['ochre' if j in [1,5,9,11] else 'light']);c.setLineWidth(1.5 if j in [1,5,9,11] else .6);c.arc(cx-r,cy-r,cx+r,cy+r,55,300)
 txt(c,'RITMO / COLOR / ESPACIO',xx+18,yy+hh-25,ww-36,10,'Bold','white')
 txt(c,'Teoría musical · Diseño sonoro · Producción y mezcla',m,116 if ph else 88,(W-2*m) if ph else W*.47,15,'Body','muted')
 txt(c,'EDICIÓN R2 · CANDIDATA REVISADA',m,36,W-2*m,10,'Bold','teal')
 c.showPage()
def _check_authorization(mode):
 # This build is specifically the authorized Melodic Techno R2 candidate.
 # PREPRESS-002 source ZIP remains immutable; a new release requires new evidence and authorization.
 q=json.loads((R/'AUTHORIZATION.json').read_text())
 assert mode in ('TABLET','PHONE') and mode in q['scope']
 assert q['reference']=='https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/290#issuecomment-8201888449'
 assert q['authorization']=='GO_PDF_REBUILD_CANDIDATE_ONLY' and q['final_release']=='NO_GO_UNTIL_OWNER_ACCEPTANCE'
 z=R.parent/'f07r2/FM1-MUSIC-LAB-01-F07-PREPRESS-002-R1.zip'
 assert hashlib.sha256(z.read_bytes()).hexdigest()==q['source_zip_sha256']=='920406ab11399b2e5dcc6e761d6dd98207403e0b25961afae7a7489d0a844591'
 pin=R.parent/'f07/evidence/R1-PINS.txt'
 assert hashlib.sha256(pin.read_bytes()).hexdigest()==q['base_pin_sha256']
 for line in pin.read_text().splitlines():
  h,n=line.split('  ',1);assert hashlib.sha256((R.parent/n).read_bytes()).hexdigest()==h
 assert len(A)==68 and len(pp.source_lessons())==86 and q['audio_regeneration'] is False
def render(mode):
 _check_authorization(mode)
 return _future_render_after_separate_authorization(mode)
def _future_render_after_separate_authorization(mode):
 _check_authorization(mode)
 QA.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
 ph=mode=='PHONE';W,H=(390,844) if ph else (800,500)
 pages=model(mode);n=len(pages);mapping={p['id']:i+1 for i,p in enumerate(pages)};chap={ch:next(p['id'] for p in pages if p.get('ch')==ch) for ch in CHAPTERS}; overlays=[];qrmeta=[];bounds=[]
 name='FM1-MUSIC-LAB-01-MELODIC-TECHNO'+('_phone' if ph else '')+'.pdf';tmp=QA/(name+'.base.pdf');c=canvas.Canvas(str(tmp),pagesize=(W,H),pageCompression=1)
 c.setTitle('FM1 MUSIC LAB 01 — Melodic Techno');c.setAuthor('FM1 MUSIC LAB · DOTJAV');c.setSubject('Curso original de teoría, síntesis y producción. R2, revisión técnica previa a aceptación editorial.')
 for i,p in enumerate(pages):
  num=i+1;c.bookmarkPage(p['id'])
  if p['id'] in chap.values():c.addOutlineEntry(CHAPTERS[p['ch']],p['id'],0)
  if p['kind']=='cover':
   c.addOutlineEntry('Portada',p['id'],0);cover(c,W,H,mode);continue
  if p['kind'] in ['route','toc','terms','end'] and p['id'] in ['ROUTES','INDEX','TERMS','FIN']:c.addOutlineEntry(p['title'],p['id'],0)
  if p['kind']=='prepress':
   renderPDF.draw(p['drawing'],c,0,0)
   c.linkRect('', 'INDEX',(20,5,220,28),relative=0,thickness=0)
   for q in p['links']:
    c.linkURL(q['url'],q['rect'],relative=0,thickness=0)
    qrmeta.append({'page':num,'id':q['id'],'url':q['url'],'rect':q['rect'],'qrbox':[q['rect'][2]-67,q['rect'][1]+7,q['rect'][2]-7,q['rect'][1]+67],'section':'lesson'})
   txt(c,f'{num:03} / {n:03}',W-95,24,80,10,'Bold','muted')
   bounds.append({'page':num,'id':p['id'],'kind':'prepress','bottom':min(x['box'][1] for x in p['audit'])})
   c.showPage();continue
  m,y=header(c,p,W,H,num,n,mode);avail=W-2*m
  if p.get('ch'):y=label(c,p['ch']+' · '+CHAPTERS[p['ch']],m,y,avail,12 if ph else 11)-4
  title=p['title']+(' · '+str(p['part'])+'/'+str(p['total']) if p['kind']=='common' and p['total']>1 else '')
  y=txt(c,title,m,y,avail,27 if ph else 30,'Title')-11
  kind=p['kind'];low=33
  if kind=='route':
   body='Guía universal, en español, sin depender de un DAW. Sigue el orden desde cero y usa el audio original cuando quieras comprobar contrastes. El contenido siempre se puede estudiar offline; los enlaces y QR privados requieren acceso del propietario a Drive. Las referencias de artistas son documentales: no se descargó ni reprodujo música protegida.'
   y=txt(c,body,m,y,avail,15 if ph else 14)-16
   for t,dest,desc in [('APRENDIZAJE',chap['00'],'Del sonido y el pulso a la creación musical.'),('PRODUCCIÓN',chap['13'],'Proyecto original de 48 compases, desde sesión vacía.'),('DIAGNÓSTICO','TERMS','Encuentra un problema, hipótesis y prueba.'),('EXPERIMENTACIÓN',chap['14'],'Patrones, armonías y arreglos alternativos.')]:
    box(c,m,y-57,avail,57,'light','line');label(c,t,m+10,y-9,avail-20,12 if ph else 11);txt(c,desc,m+10,y-25,avail-20,14 if ph else 12)
    c.linkRect('',dest,(m,y-57,W-m,y),relative=0,thickness=0);y-=61
   y=txt(c,'El bloque común conserva F02. Se han conciliado 86 lecciones y 68 recursos; las marcas de set o tutorial no son eventos internos de la obra. Percepción humana pendiente de valoración.',m,y,avail,12 if ph else 11,'Body','muted')
  elif kind=='toc':
   rows=list(CHAPTERS.items());rows=rows[p['part']*10:(p['part']+1)*10] if ph else rows
   cols=1 if ph else 2;cw=(avail-16*(cols-1))/cols;rh=36 if ph else 34;start=y
   for k,(ch,title) in enumerate(rows):
    col=k//(10 if ph else 9);row=k%(10 if ph else 9);xx=m+col*(cw+16);yy=start-row*rh
    label(c,ch,xx,yy,cw,12 if ph else 11);txt(c,title,xx+32,yy,cw-70,14 if ph else 12,'Bold');txt(c,str(mapping[chap[ch]]),xx+cw-32,yy,32,12 if ph else 11,'Bold','teal');rline(c,xx,yy-26,xx+cw,yy-26)
    c.linkRect('',chap[ch],(xx,yy-rh,xx+cw,yy+1),relative=0,thickness=0)
   y=start-min(len(rows),10 if ph else 9)*rh-12
   for j,(title,dest) in enumerate([('Cuatro rutas','ROUTES'),('Glosario','GLOSARIO'),('Fuentes','FUENTES'),('Audios','AUDIOS'),('Repaso','REPASO'),('Índice temático','TERMS')]):
    if ph:
     yy=y; y=txt(c,title,m,y,avail,12,'Bold','teal')-5;c.linkRect('',dest,(m,y,m+180,yy),relative=0,thickness=0)
    else:
     xx=m+j*avail/6;txt(c,title,xx,y,avail/6,11,'Bold','teal');c.linkRect('',dest,(xx,y-18,xx+avail/6,y),relative=0,thickness=0)
   if not ph:y-=20
  elif kind=='gloss':
   cols=1 if ph else 2;rows=p['rows'];cw=(avail-18*(cols-1))/cols
   ys=[y]*cols
   for k,r in enumerate(rows):
    col=0 if ph else k%2;xx=m+col*(cw+18);yy=ys[col]
    yy=txt(c,r[0]+' / '+r[1],xx,yy,cw,14 if ph else 11.5,'Bold','teal')-2
    yy=txt(c,r[2],xx,yy,cw,14 if ph else 12)-9;ys[col]=yy
   y=min(ys)
  elif kind=='sources':
   for id,t,desc,url in p['rows']:
    yy=y;y=txt(c,id+' · '+t,m,y,avail,13,'Bold','teal')-3;y=txt(c,desc,m,y,avail,12 if not ph else 14)-4
    y=txt(c,'Abrir fuente verificada ↗',m,y,avail,12 if ph else 11,'Bold','teal')-9;c.linkURL(url,(m,y+4,W-m,yy),relative=0,thickness=0)
  elif kind=='audindex':
   cols=1 if ph else 2;cw=(avail-18*(cols-1))/cols;start=y
   rh=86 if ph else 82;qh=62 if ph else 58
   for j,a in enumerate(p['rows']):
    col=0 if ph else j%2;row=j if ph else j//2;xx=m+col*(cw+18);yy=start-row*rh
    rect=(xx,yy-rh+5,xx+cw,yy)
    box(c,xx,yy-rh+5,cw,rh-5,'white','line')
    size=12 if ph else 11
    v=txt(c,a['id'],xx+7,yy-5,cw-qh-25,size,'Bold','teal')
    v=txt(c,a['title'],xx+7,v-2,cw-qh-25,size,'Body')
    v=txt(c,fmt(a['duration_s'])+' s · '+fmt(a['peak_dbfs'])+' dBFS',xx+7,v-2,cw-qh-25,size)
    if v<yy-rh+6:raise ValueError(('audio card overflow',a['id'],v,yy))
    qx=xx+cw-qh-7;qy=yy-rh/2-qh/2
    qr_code(c,a['drive']['url'],qx,qy,qh)
    c.linkURL(a['drive']['url'],rect,relative=0,thickness=0)
    qrmeta.append({'page':num,'id':a['id'],'url':a['drive']['url'],'rect':rect,'qrbox':[qx,qy,qx+qh,qy+qh],'section':'library'})
   y=start-math.ceil(len(p['rows'])/cols)*rh
  elif kind=='review':
   cols=1 if ph else 1
   for ch,title,body,answer in p['rows']:
    yy=y;y=txt(c,ch+' · '+title,m,y,avail,12,'Bold','teal')-2;y=txt(c,body,m,y,avail,14 if ph else 12)-3;y=txt(c,answer,m,y,avail,14 if ph else 12,'Bold')-7
    rline(c,m,y,W-m,y);c.linkRect('',chap[ch],(m,y,W-m,yy),relative=0,thickness=0);y-=7
  elif kind=='terms':
   terms=[('Frecuencia / altura','C01'),('BPM / compás','C02'),('Velocity / gate','C03'),('Notas / octava','C04'),('Acordes / arpegio','C05'),('Osciladores / tipos','C06'),('ADSR / filtro','C07'),('LFO / automatización','C08'),('Delay / reverb','C09'),('Mezcla / EQ / sidechain','C10'),('Ritmo y swing',chap['04']),('Bajo en conflicto con kick',chap['05']),('Progresiones e inversiones',chap['06']),('Motivo y arpegio',chap['07']),('Patches INIT',chap['08']),('Arreglo sin evolución',chap['12']),('Proyecto acumulativo',chap['13']),('Variantes de laboratorio',chap['14']),('FM1 y SEQTIK',chap['15']),('Medidas reales','MED-01')]
   cols=1 if ph else 2;cw=(avail-16*(cols-1))/cols;start=y
   for j,(t,dest) in enumerate(terms):
    col=0 if ph else j%2;row=j if ph else j//2;xx=m+col*(cw+16);yy=start-row*24
    txt(c,t+' · '+str(mapping[dest]),xx,yy,cw,12,'Bold','teal');c.linkRect('',dest,(xx,yy-20,xx+cw,yy+1),relative=0,thickness=0)
   y=start-math.ceil(len(terms)/cols)*24
  elif kind=='end':
   y=txt(c,'Con esta guía puedes construir una sesión original desde cero y explicar cada decisión. Las pruebas sonoras y medidas se refieren al sintetizador matemático de laboratorio; los ejercicios propuestos y la compatibilidad con dispositivos específicos se distinguen de los resultados observados.',m,y,avail,16)-20
   for t,d in [('Volver a fundamentos','C01'),('Volver a taller',chap['13']),('Volver a laboratorio creativo',chap['14']),('Biblioteca de audio','AUDIOS')]:
    yy=y;y=txt(c,t,m,y,avail,15,'Bold','teal')-12;c.linkRect('',d,(m,y,W-m,yy),relative=0,thickness=0)
   for t,url in [('Recursos del volumen en Drive',json.load(open(I/'PRIVATE-LINKS.json'))['volume']),('Fundamentos y audio común en Drive',json.load(open(I/'PRIVATE-LINKS.json'))['common'])]:
    yy=y;y=txt(c,t,m,y,avail,13,'Bold','teal')-9;c.linkURL(url,(m,y,W-m,yy),relative=0,thickness=0)
   y=txt(c,'R2 · alcance documental C04 y objetivo C05 aceptado por Dirección; escucha perceptiva y aceptación definitiva del propietario pendientes.',m,y,avail,12,'Body','muted')
  if y<low:raise ValueError((mode,p['id'],kind,y))
  bounds.append({'page':num,'id':p['id'],'bottom':y,'kind':kind})
  c.showPage()
 c.save()
 doc=fitz.open(tmp);sources={}
 for o in overlays:
  f=o['src'];src=sources.setdefault(f,fitz.open(f));pg=doc[o['page']-1];rect=fitz.Rect(o['x'],H-o['y']-o['h'],o['x']+o['w'],H-o['y']);pg.show_pdf_page(rect,src,0,keep_proportion=True)
 out=OUT/name;doc.save(out,garbage=4,deflate=True);doc.close()
 for src in sources.values():src.close()
 (QA/(mode+'-map.json')).write_text(json.dumps({'mode':mode,'pages':mapping,'chapters':chap,'bounds':bounds,'qrs':qrmeta,'overlays':len(overlays),'pdf':name,'dimensions':[W,H]},indent=2,ensure_ascii=False))
 print(mode,n,'pages',out.stat().st_size,flush=True)
if __name__=='__main__':
 for mode in ([os.environ['BOOK_MODE']] if 'BOOK_MODE' in os.environ else ['TABLET','PHONE']):
  render(mode)

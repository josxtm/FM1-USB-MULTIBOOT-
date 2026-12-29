from pathlib import Path
import json,re,copy
P=Path(__file__).parent
G=P.parent/'F03-BIBLIOTECA'/'GRAPHIC-CATALOG.json'
graphics=json.loads(G.read_text())['graphics']; raw=(P/'FUNDAMENTOS-COMUNES-V1.0.md').read_text()
units={}
for m in re.finditer(r'^## (C\d\d) · ([^\n]+)\n(.*?)(?=^## |\Z)',raw,re.M|re.S):
 id,title,text=m.groups()
 units[id]={'id':id,'title':title,'reference':f'FUNDAMENTOS-COMUNES-V1.0.md#{id}','prerequisites':[] if id=='C01' else [f'C{int(id[1:])-1:02}'],'graphics':[g['id'] for g in graphics if g['unit']==id],'audio':sorted(set(re.findall(r'AU-C\d\d-[AB](?:/B)?',text))),'exercise':f'EX-{id}','routes':['aprendizaje','produccion','diagnostico','experimentacion']}
 # expand slash notation AU-C03-A/B
 units[id]['audio']=[s for a in units[id]['audio'] for s in ([a[:-2],a[:-3]+'B'] if a.endswith('/B') else [a])]
# Explicit minimal basic educational recipes, not rendered music.
def evt(note,on,dur,vel=80,channel=1):return {'note_midi':note,'onset_ticks':on,'duration_ticks':dur,'velocity':vel,'channel':channel}
def entry(id,kind,title,recipe,expected):
 template=json.loads((P.parent/'F01-PROTOCOLO'/'AUDIO-MANIFEST-TEMPLATE.json').read_text())['record_template']
 a=copy.deepcopy(template);a.update(id=id,lesson_id=id.split('-')[1],kind=kind,title=title,pedagogical_intent=title,expected=expected)
 a['recipe'].update(recipe);return a
r=[]
r+=[entry('AU-C01-A','CONCEPTO','Altura, 220 frente a 440 Hz',{'signal_spec':{'wave':'sine','frequencies_hz':[220,440],'duration_each_s':1,'gap_s':.25,'amplitude_peak':.2}},'Segunda altura una octava por encima.'),
entry('AU-C01-B','COMPARACION_A_B','Timbre a fundamental fija',{'signal_spec':{'basis_f0_hz':220,'components_A':[1],'components_B':[1,.5,1/3], 'duration_each_s':1,'comparison':'match reference RMS, prevent clipping'}},'Misma altura, color distinto.'),
entry('AU-C02-A','COMPARACION_A_B','Pulso recto y swing',{'meter':[4,4],'bpm':120,'signal_spec':{'kind':'click','straight_offsets_ticks':[0,480,960,1440,1920,2400,2880,3360],'swing_offsets_ticks':[0,640,960,1600,1920,2560,2880,3520]}},'La segunda subdivisión se retrasa, beat estable.')]
# MIDI percusion logical mapping for teaching, no claim of device map
g=[]
for name,steps,note,vel in [('kick',[1,5,9,13],36,100),('clap',[5,13],39,90),('hat',[3,7,11,15],42,70)]:
 for step in steps:g.append({**evt(note,(step-1)*240,120,vel,10),'role':name,'accent':name=='kick' and step in [1,9]})
r += [entry('AU-C03-A','PATRON','Grid básico original de clase',{'bpm':120,'meter':[4,4],'midi_events':sorted(g,key=lambda x:(x['onset_ticks'],x['note_midi'])),'parameters':[{'name':'percusion','value':'mapeo didáctico GM; verificar backend, no muestras'}]},'Posiciones independientes de las velocidades, acentos separados.'),
entry('AU-C03-B','CONCEPTO','Piano roll básico: C4 E4 G4 y silencio',{'bpm':120,'meter':[4,4],'midi_events':[evt(n,i*960,960) for i,n in enumerate([60,64,67])]},'Tres negras, cuarto tiempo en silencio.'),
entry('AU-C04-A','CONCEPTO','Intervalos aislados',{'bpm':120,'meter':[4,4],'midi_events':[evt(60,0,480),evt(63,960,480),evt(60,1920,480),evt(64,2880,480)]},'Tercera menor y mayor, sin melodía de referencia.'),
entry('AU-C05-A','CONCEPTO','Triadas aisladas y arpegio básico',{'bpm':120,'meter':[4,4],'midi_events':[evt(n,0,960) for n in [60,64,67]]+[evt(n,1920,960) for n in [60,63,67]]+[evt(n,3840+i*960,960) for i,n in enumerate([60,64,67,64])]},'Mayor/menor cambia tercera; después notas sucesivas.'),
entry('AU-C06-A','COMPARACION_A_B','Cuatro fuentes de onda ideal',{'signal_spec':{'fundamental_hz':220,'waves':['sine','triangle','square','saw'],'duration_each_s':1,'comparison':'match reference RMS, band-limited digital implementation'}},'Misma fundamental, espectro y carácter cambiantes.'),
entry('AU-C07-A','COMPARACION_A_B','Filtro paso bajo',{'signal_spec':{'fundamental_hz':220,'wave':'saw','cutoff_A_hz':1100,'cutoff_B_hz':350,'filter_model':'document before render'}},'Corte más bajo atenúa parte de armónicos altos.'),
entry('AU-C07-B','COMPARACION_A_B','Envolvente ADSR',{'signal_spec':{'base':{'A_ms':50,'D_ms':100,'S':.6,'off_ms':500,'R_ms':200},'variant':{'A_ms':200,'D_ms':100,'S':.6,'off_ms':500,'R_ms':200},'fundamental_hz':220}},'Ataque lento tarda más en alcanzar máximo.'),
entry('AU-C08-A','COMPARACION_A_B','LFO hacia cutoff hipotético',{'signal_spec':{'rate_hz':2,'center_hz':1000,'depth_A_hz':0,'depth_B_hz':200,'duration_s':2}},'Variación de color periódica, no cambio de tempo.'),
entry('AU-C09-A','COMPARACION_A_B','Delay seco y procesado',{'signal_spec':{'pulse':'short synthetic click','delay_ms':250,'feedback':.35,'mix_A':'dry','mix_B':'wet+dry, exact ratio before render'}},'Repeticiones equidistantes con decaimiento.'),
entry('AU-C10-A','COMPARACION_A_B','Enmascaramiento y corrección de nivel',{'meter':[4,4],'bpm':120,'midi_events':[evt(36,0,960,80,2),evt(36,960,960,80,2)],'comparison_constant':['original rhythm','pitch','duration','matched listening loudness if timbre is compared'],'parameters':[{'name':'gain staging/temporal placement','value':'choose exact safe levels from rendered signal'}]},'La corrección separa los roles sin clipping; análisis real pendiente.') ]
(P/'FOUNDATION-MAP.json').write_text(json.dumps({'version':'1.0','units':list(units.values())},ensure_ascii=False,indent=2))
(P/'AUDIO-COMMON-RECIPES.json').write_text(json.dumps({'version':'1.0','status':'PLANNED_NO_AUDIO','recipes':r},ensure_ascii=False,indent=2))

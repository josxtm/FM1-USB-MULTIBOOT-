"""C04/C05 source update only. C01–C03 graphics/types/data unchanged."""
import json, csv, hashlib, re
from pathlib import Path
R=Path(__file__).resolve().parents[1];old=R.parent/'f07';E=R/'evidence';I=R/'inputs'
base=json.load(open(old/'evidence/MATRIZ-CORRESPONDENCIA.json'))
a=json.load(open(E/'audio-delta-manifest.json'));by={x['id']:x for x in a}
receipts={x['id']:x for x in json.load(open(E/'DRIVE-DELTA-READBACK.json'))}
assert set(receipts)==set(by) and all(x['metadata'] and x['private'] and x['readback'] for x in receipts.values())
prior=json.load(open(old/'inputs/audio-manifest.json'))
for x in a:
 q=receipts[x['id']]
 x['drive']={'id':q['drive_id'],'url':q['url'],'sha256':q['sha256']}
(I/'audio-manifest.json').write_text(json.dumps(prior+a,ensure_ascii=False,indent=2))
# Exact segment mapping (zero-based indexes in the versioned recipe). Existing resource retained only where didactically relevant.
M={}
def m(id,new,oldids,note,state='EXACT'):
 assert id not in M
 M[id]={'new':{('AU-P2-'+k):v for k,v in new.items()},'old':oldids,'state':state,'note':note}
m('C03',{'GRID':[0,1,2,3]},['AU-C03-A','AU-C03-B'],'Patrón 120 BPM. A/B sólo hat 7 V70→50; C/D sólo gate C4 960→480. Los dos audios R1 siguen explicando el esquema base.')
m('C04',{'SCALES':[0,2,3]},['AU-C04-A'],'Escucha C mayor, D menor natural y quinta G3→D4. Intervalos aislados R1 siguen como referencia.')
m('C05',{'AM':[0,1]},['AU-C05-A'],'Triadas C y arpegio R1; delta Am 57/60/64 frente 60/64/69; no cambia las clases.')
m('C09',{'DELAY':[0,1,2,3]},['AU-C09-A'],'Delta A seco, B 250ms, C 900ms (feedback 0,35), D difusión; C demuestra la solución de 100 BPM. Retornos finitos, 5 s; no atribuir reverb a R1.')
m('C10',{'MIX-C10':[0,1,2]},['AU-C10-A'],'Gráfico R1 A/B cambia timing y gain a la vez; NO es prueba de causa única. Delta A/B sólo +250ms; B/C sólo gain 0,45→0,28. A/C ilustra el principio combinado con nuevo gate960; no es el PCM anterior ni mismo nivel total.')
m('G01-02',{'LAYERS':[0,1]},[],'Variante nueva de cuatro compases numerados 1–4, notas reutilizadas de c5–8 y pad c9–12. A kick/bajo; B conserva ambos y añade un acorde por compás. No se atribuye al proyecto c1–4 original.')
m('G01-03',{'TEXTURE':[0,1]},[],'A pad ataque180; B arp gate120. Misma armonía y duración, cambio de instrumento/articulación, no prueba de una sola variable ni regla universal de subestilo.')
m('G02-01',{'TIMBRE-PITCH':[0,1,2]},['AU-G-LEAD'],'A/B misma nota C4 y corte 4200/450 Hz; B/C +3 semitonos. Ejercicio propio no patch ni pasaje de Bodzin.')
m('G02-02',{'TEXTURE-FX':[0,1,2]},[],'Triada Cm sostenida, ataque20/180ms, después delay moderado. A/B y B/C aislados; A/C multivariable. No reproduce Endless.')
m('G02-04',{'LAYERS':[2,3,4]},[],'Base original reubicada; C base, D suma pad, E suma lead. Cada etapa conserva los eventos previos. Ejercicio propio, no reproducción de Eternity.')
m('G02-06',{'LAYERS':[2,3,4,5]},[],'Los tiempos del tutorial son documentales. Clips propios C–F son material de práctica de capas, NO el orden ni audio del tutorial. Guardado real por el lector pendiente. No se necesita render del tutorial.','DOCUMENTARY')
m('G03-02',{'BASS-ROUTE':[0,1]},['AU-G-BASS'],'c5 bajo C2 seco y LFO opcional 2 Hz ±200 alrededor de 900 Hz; LFO reiniciado por nota en este modelo. La vía de control y la de audio siguen separadas.')
m('G03-03',{'REGISTER':[0,1]},[],'C2 sostenido fijo, Cm C4/Eb4/G4 frente C5/Eb5/G5, mismos niveles y duraciones.')
m('G04-01',{'PERCUSSION':[0]},[],'Kick c1 repetido cuatro veces; pulsos 1/5/9/13, V100, gate120 y acento 1/9.')
m('G04-02',{'PERCUSSION':[1,2,3]},[],'B sólo kick c14, C añade clap y hat, D hat 7 V50. Misma semilla de percusión por evento, no otro compás.')
m('G04-04',{'PERCUSSION':[2,3,4]},[],'C V70 gate120; D V50 gate120; E V70 gate60. En el modelo one-shot C/E son idénticos a PCM, no afirmar diferencia sonora.')
m('G04-06',{'PERCUSSION':[5,6]},['AU-G-OPENHAT'],'Comparación exacta c13 cerrado vs cerrado+abierto (7/15 V60). AU-G-OPENHAT aislado conserva ventana 230 ms.')
m('G05-04',{'C2-SPECTRUM':[0,1,2]},[],'Seno, triángulo, sierra de C2: RMS real igualado 0,14 antes del factor común. Misma raíz y duración; no LUFS ni percepción igualada.')
m('G05-05',{'ACID-PROGRESS':[0,1]},['AU-LAB-ACID'],'Patrón exacto y filtro fijo/progresivo. AU-LAB-ACID 450/900 fijo. Q y glide de 60ms son ensayos opcionales dependientes del motor; no acreditados ni simulados como circuito real.')
m('G06-01',{'SCALES':[1,2]},[],'C menor natural y transpuesta D menor, misma duración y onda por nota.')
m('G06-03',{'VOICING':[0,1]},['AU-G-HARMONY'],'c9–12 conserva raíces del bajo, gate y clases; sólo cambia voicing pad.')
m('G06-04',{'TENSION':[0,1]},[],'Pad Cm constante. A D5 gate240 en paso1 y Eb5 gate960 en paso5; B D5 gate3840. Cambian altura y duración, comparación musical multivariable.')
m('G07-01',{'LEAD-GATE-AB':[0],'ARP-STAGES':[0]},[],'c17 lead seco exacto y c17–20 con pad. La escucha del lead base ya no usa notas C4/G4 aisladas.')
m('G07-02',{'ARP-STAGES':[2,3]},[],'c21 arp seco exacto frente acorde sostenido diferente instrumento: contraste articulación/textura, no una variable.')
m('G07-03',{'TRANSPOSE':[0,1,2,3]},[],'Dos parejas: c17 lead y c21–24 conjunto; +2 sólo partes melódicas, percusión idéntica.')
m('G07-04',{'LEAD-GATE-AB':[0,1]},[],'M-A/M-B: c17 onsets 61920 y 63600 absolutos, notas 75/72, V87/76, gates 360/480 vs 360/240. Sólo cambia gate de C5. Misma envolvente y cola, seco, sin normalización independiente. A/B renderizado.')
m('G08-04',{'FM':[0,1,2,3]},[],'C4 índice 0/0,5/1,15, ratio2:1, LPF4200, ADSR12/140/0,30/115. D aplicación original c17. No es un motor firmware.')
m('G08-05',{'PAD-ATTACK':[0,1]},[],'c9 gate3360, V74, tres voces, A180/20ms. Mantiene otros parámetros.')
m('G08-06',{'ARP-STAGES':[1,2]},['AU-G-FX-AB'],'Nota C5 gate120 y patrón c21 secos; delay R1 seco/procesado como ejemplo separado.')
m('G08-07',{'MORPH':[0,1,2]},['AU-C06-A'],'Interpolación matemática de seno/sierra A3, RMS igual, no instrumento wavetable acreditado. R1 cuatro ondas es alternativa explícita.')
m('G09-02',{'AUTOMATION':[0,1]},['AU-G-FILTER-AB'],'A fijo900; B 450/600/900/450 interpolado global por compás sobre c5–8, no retrigger ADSR. R1 A/B estático permanece separado.')
m('G09-03',{'PERFORMANCE':[0,1]},[],'c33–40 fijo900 vs 450→900→450 en ocho compases; corte sólo del bajo, control continuo por muestras. Variante no altera mezcla final R1.')
m('G10-02',{'REVERB':[0,1]},[],'Pad bypass vs retorno difuso FIR sintético 72 taps, predelay 20ms, envolvente RT60 1,8s, wet 0,30. Modelo didáctico, no reverb física ni del proyecto R1.')
m('G10-03',{'SAT':[0,1]},[],'Bypass vs tanh(2x) más ganancia compensadora RMS explícita; no constituye prueba perceptiva.')
m('G10-04',{'SEND':[0,1]},['AU-G-FX-AB'],'Dos pistas a bus compartido. Dry idéntico; cambia sólo envío arp 1→0,25. R1 delay por pista no se confunde con send.')
m('G11-02',{'HP':[0,1]},[],'Pad mismo render, HP Butterworth digital de primer orden 150Hz frente bypass; gráfico de primer orden es aproximación analógica, no FFT.')
m('G11-03',{'SIDECHAIN':[0,1]},[],'Detector kick, compresión sólo de bajo, 4:1, ataque5 release100ms, umbral calculado para ~3dB de control máximo. No implica demostración de hardware.')
m('G11-04',{'MONO':[0,1]},['AU-G-FINAL'],'Estéreo c21–22 frente fold (L+R)/2 en ambos canales. Mismo PCM fuente, no normalización separada.')
m('G13-01',{},[],'P00 es checkpoint sin eventos, no se necesita grabar silencio. Fixture P00-SESSION.json conserva 48 compases, 126 BPM, 4/4, 960 PPQN y 8 pistas, sin DAW ni persistencia física validados.','NON_AUDIO')
m('G13-05',{'ARP-STAGES':[0,2,4]},['AU-G-ARP'],'c17–20 lead+pad, c21 arp seco y c21–24 lead/pad/arp. No afirmar importación/captura de un DAW.')
m('G14-01',{'MINIMAL-8':[0,1]},['AU-LAB-MINIMAL'],'A ocho compases control; B variantes c4 y c7 (paso11 ausente, V65 paso7). R1 cuatro compases se distingue de práctica extendida A-A-A-B-A-A-B-A.')
m('G14-02',{'ACID-PROGRESS':[0,1]},['AU-LAB-ACID'],'Dos comparaciones: A/B R1 corte fijo 450/900; delta A fijo450 vs B 450/600/750/900 global 4 compases. Q/glide/versión con kick son prácticas opcionales externas, no ejecutadas.')
m('G15-01',{},['AU-G-FINAL'],'Anexo arquitectónico: el proyecto es ejemplo universal, no evidencia FM1/ARM64. No fabricar audios FM1 para justificar la ruta.','DOCUMENTARY')
m('G15-02',{},['AU-G-PAD'],'Pad universal como referencia del concepto; consultar firmware/unidades documentadas antes de usarlo, no equivalencia de presets. Prueba de aparato no autorizada.','DOCUMENTARY')
m('G15-03',{'LEAD-GATE-AB':[0]},[],'Ejemplo universal exacto c17 y datos PPQN; no valida importación SEQTIK u otro DAW.','DOCUMENTARY')
m('G15-04',{},['AU-G-BASS'],'Referencia didáctica universal de LPF y ADSR; DSP-LAB gated sin prueba sonora. No activar ni sintetizar una falsa salida del módulo.','DOCUMENTARY')
m('G15-05',{},[],'Ruta MIDI/audio y reloj en papel no tiene audio específico. Prueba de equipos físicos fuera de alcance.','DOCUMENTARY')
m('G16-01',{'LEAD-GATE-AB':[0]},[],'A exacto paso10 onset 2160 y gate480, termina tick2640. Se oye el c17 completo; no confundir con swing.')
m('G16-02',{},['AU-G-FINAL'],'Referencia original completa para autoevaluación. Escucha humana, puntuación del lector y nueva evidencia pendientes.','DOCUMENTARY')
expected={x['id'] for x in base if x['audio_state']!='EXACT'}
assert set(M)==expected and len(M)==49
for id,x in M.items():
 for aid,idx in x['new'].items():
  assert aid in by and id in by[aid]['recipe']['lesson_ids'] and all(0<=i<len(by[aid]['recipe']['segments']) for i in idx)
 for aid in x['old']:assert aid in {y['id'] for y in prior}
# preserve 86/86 graph kinds, data keys and titles; only links/notes/state change.
out=[]
for line in (old/'src/registry.txt').read_text().splitlines():
 id,kind,key,title,status,ids,note=line.split('|')
 if id in M:
  x=M[id];status=x['state'];ids=','.join(x['old']+list(x['new']));note=x['note']
 out.append('|'.join([id,kind,key,title,status,ids,note]))
(R/'src/registry.txt').write_text('\n'.join(out)+'\n')
# explicit segment timestamps, technical data remains in private manifest, compact user-visible labels
for id,x in M.items():
 x['segments']=[]
 for au,idx in x['new'].items():
  s=by[au]['recipe']['segments']
  x['segments'].extend({'audio':au,'segment_index':i,'label':s[i]['label'],'start_frame':s[i]['start_frame'],'end_frame':s[i]['end_frame'],'start_s':s[i]['start_s'],'end_s':s[i]['end_s']} for i in idx)
 x['perceptual']='NOT_EXECUTED'
(I/'AUDIO-DELTA-LESSONS.json').write_text(json.dumps(M,ensure_ascii=False,indent=2))
# P00 metadata; no dummy WAV.
P=json.load(open(I/'project.json'))
(E/'P00-SESSION.json').write_text(json.dumps({'title':'P00 · sesión vacía de enseñanza','BPM':126,'meter':[4,4],'PPQN':960,'bars':48,'tracks':[{'role':r,'events':[]} for r in P['roles']],'effects':[],'automation':[],'transpose':0,'physical_DAW_test':'NOT_EXECUTED'},ensure_ascii=False,indent=2))
# C04 evidence; prior entries unchanged.
path=R/'master/ARTIST-TIMESTAMPS.json';data=json.load(open(old/'master/ARTIST-TIMESTAMPS.json'))
data['gate']='PARTIAL_PRIMARY_EVENT_EVIDENCE / BLOCKED_TIMESTAMP_NAMED_ARTISTS'
data['entries'] += [
 {'artist':'Le Brave','work':'Idea','edition':'single Idea, Teoxane Production, 20 Nov 2026, 3:40; Beatport track ID 31066566 linked by label; corroborating retailer album B0HNKS7XBK','url':'https://www.beatportal.com/articles/1706194-waves-of-nostalgia-le-brave-crafts-summer-infused-cinematic-techno-on-idea','recording_reference':'https://www.beatport.com/track/idea/31066566','edition_metadata':'https://music.amazon.com.br/albums/B0HNKS7XBK','timestamp':'02:19','event':'drop final; la etiqueta explica que un loop vocal corto, inicialmente ensayado en la intro, fue desplazado a justo antes del drop. El inicio exacto de la voz NO está especificado.','method':'lectura de artículo de Teoxane Production (sello responsable de la edición; entrevista con el productor) publicado 20-11-2026; título enlace directo a track 31066566, metadata Amazon: una pista, 3:40, sello/fecha coinciden. Beatport ficha de destino no accesible por herramienta; no inferir subtítulo de mezcla.','musical_event_documented':True,'musical_event_verified':False,'verification_scope':'evento interno DOCUMENTADO POR FUENTE PRIMARIA, sin comprobación auditiva ni medición directa; no trasladar a remix, set ni edición diferente','lesson':'G02-05 y G12-03, tensión y retorno (contrastar con el proyecto propio, jamás copiar)'},
 {'artist':'KVNDRA','work':'Cluster','edition':'vídeo del autor How to make melodic techno | song breakdown, 01 Oct 2024','url':'https://www.youtube.com/watch?v=fN5hM8Vf2m0','timestamp':'01:23; 22:52; 30:58; 32:26','event':'capítulos sobre kick/bajo, arpegios, concepto de arreglo y builds; no posiciones del máster','method':'descripción de canal oficial de artista, texto indexado; no vídeo ni sonido reproducido','musical_event_verified':False,'chapter_marks_verified':True,'lesson':'G02-06, material documental de método'}
]
data['new_search_limit']='búsqueda diferencial de análisis de productores y sellos con evento interno + tiempo. Se halló una fuente primaria específica con edición identificada; no se hallaron marcas internas primarias inequívocas de Bodzin, Brejcha, Tale Of Us o Matador. C04 no PASS total; no extraer obras. Solicitud mínima a Dirección: aceptar Le Brave como caso adicional de análisis temporal documentado y mantener las referencias previas como contexto, o aportar anotaciones temporales autorizadas de las ediciones concretas.'
path.write_text(json.dumps(data,ensure_ascii=False,indent=2))
print('mapped',len(M),'new clips',len(a), 'states', {s:sum(t['state']==s for t in M.values()) for s in set(t['state'] for t in M.values())})

# LMMS: reproducción de Tectonic y control de finales en Zen

**2026-12-04 · LMMS-REPLAY-88 / ZEN-VCA-VCF-RELEASE-88.** Receta de laboratorio para Codex. No sustituye a los WAV congelados, no autoriza selección ni publica proyectos, audio, referencias derivadas o código del maestro.

## Origen y preparación

[LMMS v1.2.2](https://github.com/LMMS/lmms/releases/tag/v1.2.2), revisión `94363be152f526edba4e884264d891f1361cf54b`, Linux x86_64; comprobado con glibc 2.41, Python 3.12.16, NumPy 2.3.5 y SciPy 1.17.0 para render y medición. La [lista de licencias de los proyectos](https://raw.githubusercontent.com/LMMS/lmms/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT) identifica a Farbro/Tectonic como CC (BY), sin versión indicada allí, e Impulslogik/Zen como Artistic 2.0. No se redistribuye ninguno. Los bloques son controladores de diagnóstico reproducibles; el binario, proyectos, muestras, modelos y maestro conservan sus licencias originales.

En una carpeta de trabajo dedicada:
```bash
set -euo pipefail
export QT_QPA_PLATFORM=offscreen
mkdir -p lmms-intake-cut70 tectonic-replay88 zen-release88
D="$PWD"
I="$D/lmms-intake-cut70"
P="$D/tectonic-replay88"
Z="$D/zen-release88"
curl -fL 'https://github.com/LMMS/lmms/releases/download/v1.2.2/lmms-1.2.2-linux-x86_64.AppImage' -o "$I/lmms.AppImage"
curl -fL 'https://raw.githubusercontent.com/LMMS/lmms/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT' -o "$I/LICENSES.TXT"
cd "$I"
printf '%s\n' \
 '6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76  lmms.AppImage' \
 '0458303ba4168e9118dc0357e7e32b6704f3029914c5cedea92885525f0278c5  LICENSES.TXT' | sha256sum -c -
chmod u+x lmms.AppImage
./lmms.AppImage --appimage-extract >/dev/null
R="$I/squashfs-root"
cd "$R/usr/share/lmms"
printf '%s\n' \
 '55226f6e609bf3008971127a6c0407240cc3b4740fa143b65abb1b79e2e135d4  projects/demos/Farbro-Tectonic.mmpz' \
 'c4bb45ad37792b38cc57d91997f7bbecd9eae7e8db2e87b69cacb9c45be4ed34  projects/demos/Impulslogik-Zen.mmpz' | sha256sum -c -
python - "$P" <<'PY'
import hashlib,sys,zlib
from pathlib import Path
src=Path('projects/demos/Farbro-Tectonic.mmpz').read_bytes()
raw=zlib.decompress(src[4:])  # Qt qCompress: longitud antes de zlib
assert hashlib.sha256(raw).hexdigest()=='77e2dd014b7dfa38e387fa2ae8124fe305aafc89233f14be9e6cfbeeb55d05c9'
(Path(sys.argv[1])/'Farbro-Tectonic.mmp').write_bytes(raw)
PY
"$R/AppRun" render "$P/Farbro-Tectonic.mmp" -f wav -a -s 44100 -x 1 -o "$P/tectonic.wav" >"$P/render.log" 2>&1
cd "$D"
```

## Tectonic: referencia invariable, audio no bit a bit

Guardar el bloque siguiente como `tectonic-replay88/freeze.py` y ejecutar `python tectonic-replay88/freeze.py`. Referencias: 190 comandos en pistas XML 7/8/9 (índices base cero); SHA de `refs.json`: `84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386`. 174 comandos puntuables con guardas: inicio entre 0,5 s incluidos y duración menos 0,5 s excluidos; fin ≤ duración menos 0,1 s. WAV estéreo float32 a 44.100 Hz, 604.800 tramas del intervalo [604.800, 1.209.600); conservar amplitud original, incluidos picos >1, sin clipping ni normalización. Mantener percusión en la mezcla sin tratarla como referencia tonal. No inferir el final audible a partir del gate. Los registros de los tres renders incluyen 18 avisos `samples/empty.wav`; no se sustituyeron esos recursos ni se eliminó percusión para la prueba base. Un error diferente o la ausencia de las muestras activas invalida la comparación hasta diagnosticarlo.

El SHA de WAV se registra por ejecución. No confundir la marca temporal RIFF PEAK con una diferencia real. Aquí también cambió el PCM: respecto del primero, las otras dos ejecuciones difieren −56,48 y −57,25 dBFS RMS. Mutear únicamente la pista 15 (Hat_o.ds) dejó todavía diferencias PCM entre dos nuevas ejecuciones (583.907 tramas, −64,37 dBFS RMS). Ese control no forma parte del benchmark y no identifica una causa única. **PASS** para reproducir comandos; **FAIL** como réplica bit a bit del audio completo; con nuevos WAV, reportar resultados como render nuevo, no como regresión exacta.

```python
from pathlib import Path
import math,hashlib,json,xml.etree.ElementTree as ET
import numpy as np
from scipy.io.wavfile import read,write
P=Path(__file__).parent.resolve()
hash=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=P/'Farbro-Tectonic.mmp'; a=P/'tectonic.wav'
d=P/'frozen'; d.mkdir(exist_ok=True)
plan=dict(rule='LMMS native command, not acoustic onset or end; pitch after track base per NotePlayHandle.cpp, centered oscillators only; percussion excluded from reference but remains in mix; no global audio gain; no tuning by scores',version='94363be152f526edba4e884264d891f1361cf54b',source_blob='c639401e308bbe918653d066cec6fdab984bb698',project=hash(p),appimage=hash(P.parent/'lmms-intake-cut70/lmms.AppImage'),local_license=hash(P.parent/'lmms-intake-cut70/LICENSES.TXT'),source_wave=hash(a),pitch_tracks=[7,8,9],window_bars=[8,16],start_filter_sec=.5,ending_guard_sec=.1,offset_ratio=.2,on_tol=.05,off_tol=.05,engine_family='stock BP ONNX, stock Dettato v2.0.1, frozen v2.77',purpose='different human-authored LMMS project; synthesized arrangement, not commercial recording; frozen before model inference',script=hash(__file__))
r=ET.parse(p)
bpm=int(r.find('head').get('bpm')); assert bpm==140
t=r.findall('./song/trackcontainer/track'); unit=60/(48*bpm)
start,end=[b*192 for b in plan['window_bars']]
notes=[]
for j,tr in enumerate(t):
 for clip in tr.findall('pattern'):
  if tr.get('muted')=='1' or clip.get('muted')=='1':continue
  for n in clip.findall('note'):
   s=int(clip.get('pos'))+int(n.get('pos')); e=s+int(n.get('len'))
   if s>=end or e<=start or int(n.get('vol'))<=0:continue
   if j==15 and tr.get('name')=='Hat_o.ds': continue
   if j not in plan['pitch_tracks']:raise RuntimeError(('unregistered active track',j,s))
   assert int(n.get('len'))>0 and not len(n) and tr.find('instrumenttrack').get('pitch')=='0'
   base=int(tr.find('instrumenttrack').get('basenote'))
   notes.append([69+int(n.get('key'))-base,(s-start)*unit,(e-start)*unit,j])
fs,x=read(a,mmap=True);assert fs==44100 and x.dtype==np.float32 and x.shape[1]==2
lo,hi=[round(q*unit*fs) for q in (start,end)]
x=x[lo:hi];assert np.isfinite(x).all() and np.count_nonzero(x)>100000
write(d/'farbro.wav',fs,x)
(d/'refs.json').write_text(json.dumps(sorted(notes,key=lambda s:(s[1],s[0],s[3])))+'\n')
plan.update(bpm=bpm,length=int(len(x)),wav_sha256=hash(d/'farbro.wav'),refs_sha256=hash(d/'refs.json'),source_samples=[lo,hi],peak=float(np.abs(x).max()))
(d/'manifest.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n')
print(plan);print('refs',len(notes))
```

Puntuación histórica, reproducida sin ajustes: misma altura MIDI y ataque a ±50 ms; para nota completa, error de final ≤ máx(50 ms, 20 % del gate). Emparejamiento uno a uno de cardinalidad máxima; cardinalidades corroboradas con mir_eval 0.8.2 (tolerancia de altura 1 cent), sin emparejar una referencia dos veces. Puntuar solo emisiones con inicio en la ventana de guardas anterior; excluir las que solo pueden emparejarse por altura e inicio con una referencia excluida (comparar sus inicios a ±50 ms y no excluir si también concuerdan con una referencia puntuable). La tercera ejecución congeló su WAV y referencias antes de inferir: Basic Pitch 0.4.0 ONNX Runtime 1.20.1 CPU, pesos `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`, mono promediado y resample_poly 1:2, onset .5/frame .3/mínimo 11 frames; Dettato 2.0.1 CPU Torch 2.7.1, promedio estéreo y conversión Audio.at(16000), salida del grouper; v2.77 de referencia en estéreo a 16 kHz, BPM 140. Entradas y pesos congelados, sin conexión de red en inferencia (guardia Python, no aislamiento del SO).

| Motor | Altura/inicio TP/FP/FN (F1) | Completa TP/FP/FN (F1) | Inferencia, pico RSS |
|---|---:|---:|---:|
| Dettato | 144/16/30 (86,23 %) | 144/16/30 (86,23 %) | 78,30 s, 1612 MiB |
| Basic Pitch | 142/20/32 (84,52 %) | 102/60/72 (60,71 %) | 0,28 s, 261 MiB |
| v2.77 | 42/32/132 (33,87 %) | 13/61/161 (10,48 %) | 15,15 s, 419 MiB |

Dettato conserva exactamente las mismas 144 identidades con ambas métricas en los tres renders. Frente al primero, Basic Pitch pierde un ataque y dos completas, sin altas; frente al segundo, pierde un ataque y cuatro completas, sin altas. v2.77 añade un ataque frente a cada render anterior sin cambio en las completas. Comparación de estabilidad frente a este renderizador, **no** son tres canciones, ni una mejora de algoritmo ni una reserva independiente. Plan del tercer render `94ed74fa822265a8e883109dd0bb0191ebb216417befa38681709df37930baf8`; PCM `23effe39019b247ba17a77331af3d389325a07a20134282cd722f5ff75171937` (WAV `411ea2d69467556d40d0c1618d096468f9383b3933fd249c690358d3edf1701c`); comparación `b37aad4dea63ff4fc2513d6381aebfe3e5b16ae95b1cef09d489f3e7b032c0fb`. No exigir que un render posterior coincida con esos hashes; exigir reconstrucción idéntica de comandos y nueva congelación de PCM. `confidence:null` y `BLOCKED_FOR_SELECTION` se conservan.


## Zen: finales de volumen y filtro separados por intervención

Se eligieron, antes de renderizar, los dos primeros comandos del patrón 6144 de la pista 2. Mismo TripleOscillator, filtro y parámetros originales; cada nota aislada se coloca en tick 48, ruteada directamente, sin FX del mezclador. Se investigan cuatro condiciones por nota, cambiando solo los parámetros de release de volumen (VCA) y/o de cutoff (VCF); nunca el gate. No son un banco calibrado ni una prueba de predicción MIDI. Guardar literalmente los archivos de los tres bloques y ejecutar `python zen-release88/prepare.py && bash zen-release88/render.sh && python zen-release88/measure.py` desde la carpeta de trabajo.

**PASS solo causal:** 16 renders, 8/8 pares duplicados con PCM idéntico. A −45 dB del RMS pico nativo, con ventana centrada de 5 ms, la última ventana con señal queda +174,558 y +167,347 ms después del comando en las dos notas nativas. Sin release de volumen queda +0,816 y −0,522 ms (sin energía de muestras a partir del comando). El release de cutoff cambia la primera cola (energía tras comando del 17,31 % al 12,77 % con VCA activo) sin mover ese indicador, y no cambia ninguna muestra de la segunda; si el VCA está cortado, da PCM idéntico activado o desactivado en ambos casos. Están separados final de comando, cola observada bajo umbral y percepción (no medida). No restar 170 ms ni asignar causa a una cola sin conocer fuente y cadena; no hay algoritmo de corrección, TP/FP/FN de transcripción ni mejora activable. Plan `2367bd57f8a5f2b44f5c5e33236f9e5ad5db5c1b72a9020d75af6e9ba151b238`; evidencia `41901c8451134a58623c48e0672dd93e8ff3d38e8aa6b406a7c50b77c0a1141c`.

### `zen-release88/prepare.py`

```python
from pathlib import Path
import copy, hashlib, json, zlib, xml.etree.ElementTree as ET
P=Path(__file__).resolve().parent
r=P.parent/'lmms-intake-cut70/squashfs-root/usr/share/lmms/projects/demos/Impulslogik-Zen.mmpz'
h=lambda data:hashlib.sha256(data).hexdigest()
raw=r.read_bytes();assert h(raw)=='c4bb45ad37792b38cc57d91997f7bbecd9eae7e8db2e87b69cacb9c45be4ed34'
x=ET.fromstring(zlib.decompress(raw[4:]));head=x.find('head');assert head.get('bpm')=='140'
q=x.findall('./song/trackcontainer/track')[2]; i=q.find('instrumenttrack')
assert i.find('instrument').get('name')=='tripleoscillator'
p=next(p for p in q.findall('pattern') if p.get('pos')=='6144')
assert len(p.findall('note'))==12
manifest={'hypothesis':'Volume and filter release are intervention-separable only in a clean single-voice witness. Compare volume release, cutoff release, and both disabled against the fixed native synth, without touching note commands.',
 'source_rev':'94363be152f526edba4e884264d891f1361cf54b','source_sha256':h(raw),'script_sha256':h(Path(__file__).read_bytes()),'license':'Artistic-2.0','source_tick':6144,'track':2,'bpm':140,'ppq':48,'sr':44100,'analysis':'5ms rolling RMS on full-band stereo frames, thresholds -35/-45/-55 dB of own original note peak, after command; pre-command equality compared within a given case',
 'cases':{}}
for k,native in enumerate(p.findall('note')[:2]):
 n=copy.deepcopy(native);n.set('pos','48')
 for va,fi in [(True,True),(False,True),(True,False),(False,False)]:
  tag=f'{k}-v{int(va)}f{int(fi)}'
  y=ET.Element(x.tag,x.attrib);y.append(copy.deepcopy(head));s=ET.SubElement(y,'song'); c=ET.SubElement(s,'trackcontainer',type='song'); t=ET.SubElement(c,'track',type='0',name='causal-only')
  it=copy.deepcopy(i);it.set('fxch','0')
  for enable,path in [(va,'eldata/elvol'),(fi,'eldata/elcut')]:
   if not enable:it.find(path).set('rel','0')
  t.append(it);cl=ET.SubElement(t,'pattern',pos='0',len='192',name='causal',type='1',muted='0',steps='16');cl.append(copy.deepcopy(n))
  b=b'<?xml version="1.0"?>\n<!DOCTYPE lmms-project>\n'+ET.tostring(y)
  (P/(tag+'.mmp')).write_bytes(b)
  manifest['cases'][tag]=dict(key=int(n.get('key')),pos=48,len=int(n.get('len')),volume=int(n.get('vol')),volume_release=it.find('eldata/elvol').get('rel'),cutoff_release=it.find('eldata/elcut').get('rel'),sha256=h(b))
(P/'plan.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
```

### `zen-release88/render.sh`

```bash
#!/bin/bash
set -euo pipefail
export QT_QPA_PLATFORM=offscreen
P=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$P/../lmms-intake-cut70/squashfs-root" && pwd)
cd "$R/usr/share/lmms"
for t in "$P"/*.mmp; do
 for r in a b; do
  "$R/AppRun" render "$t" -f wav -a -s 44100 -x 1 -o "${t%.mmp}-$r.wav" >"${t%.mmp}-$r.log" 2>&1
 done
done
```

### `zen-release88/measure.py`

```python
from pathlib import Path
import hashlib,json
import numpy as np
from scipy.io.wavfile import read
P=Path(__file__).parent
h=lambda b:hashlib.sha256(b).hexdigest()
M=json.loads((P/'plan.json').read_text())
data={};logs={}
for tag,b in M['cases'].items():
 assert h((P/(tag+'.mmp')).read_bytes())==b['sha256']
 xs=[]
 for k in 'ab':
  sr,x=read(P/(tag+'-'+k+'.wav'))
  assert sr==44100 and x.dtype==np.float32 and x.ndim==2 and x.shape[1]==2 and np.isfinite(x).all()
  xs.append(x)
 assert np.array_equal(*xs)
 data[tag]=xs[0]
 logs[tag]={'pcm_sha256':h(xs[0].astype('<f4').tobytes()),'frames':len(xs[0])}
unit=60/(140*48)
for tag,b in M['cases'].items():
 x=data[tag];base=data[tag[0]+'-v1f1'];ini=round(sr*unit*b['pos']);end=round(sr*unit*(b['pos']+b['len'])); common=min(len(x),len(base))
 # Use unprocessed native peak for all conditions of one note.
 def env(v):
  pow=np.square(v.astype(float)).mean(axis=1);size=round(sr*.005)
  return np.sqrt(np.convolve(pow,np.ones(size)/size,'same'))
 stock=env(base); ref=stock.max()
 e=env(x); temporal={}
 for db in [-35,-45,-55]:
  active=np.flatnonzero(e>=ref*10**(db/20));assert len(active)
  temporal[str(db)]=round((active[-1]-end)/sr*1000,3)
 diff=np.flatnonzero(np.any(x[:common]!=base[:common],axis=1))
 logs[tag].update(pos=ini,end=end,peak_rms=round(float(ref),7),first_change_ms=round((diff[0]-end)/sr*1000,4) if len(diff) else None,
  last_rms_support_ms_relative_to_command=temporal,tail_energy_fraction=float(np.sum(x[end:]**2)/np.sum(x**2)))
result=dict(plan_sha256=h((P/'plan.json').read_bytes()),algorithm_sha256=h(Path(__file__).read_bytes()),paired_renders_bit_exact=True,metrics=logs)
(P/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(logs,indent=1))
```

## Tectonic 223 · distinguir render histórico resuelto del nativo

Si se dispone del render completo resuelto SHA-256 `4966d7cead5ded924658827f686258b2693b763757ce54df651f04ccfc1e8bea`, se ha reproducido exactamente su recorte histórico [604800,1209600) con SciPy 1.17.0, WAV SHA `61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8` y PCM SHA `63d197a8f2e6b09ffc6bcb32dcf0e927447e40ca2dbd613843db5a0d70739bd1`. No implica que un render desde cero sea bit a bit. El nativo sin resolver se rechazó contra el manifiesto 208. [Procedimiento, hashes y alcance](TECTONIC-HISTORICAL-RECLIP-223.md).

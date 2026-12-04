# KICKER-GATE-CAP-90: duraciones de comando indistinguibles en BuzzerBeater

**04/12/2026 · PASS como prueba de no identificabilidad en esta cadena; SKIPPED como detector.** No cambian el maestro, los motores ni los criterios del banco.

## Procedencia y reproducción

*BuzzerBeater*, Jousboxx, CC BY-SA 4.0 según el [inventario de demos](https://raw.githubusercontent.com/LMMS/lmms/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT) y el [registro de inclusión en LMMS](https://github.com/LMMS/lmms/pull/3482#issuecomment-293609866). LMMS 1.2.2 x86_64, revisión `94363be152f526edba4e884264d891f1361cf54b`, mismo AppImage comprobado en el [kit LMMS](LMMS-RENDER-REPRODUCTION.md). El proyecto en ese binario tiene SHA-256 `7ad6909f877a605823280b9b1583bdb401ed05c582a1c3f5a56eaa2bb8eb8e93`. No contiene perfiles del FM-1. El [código del sintetizador Kicker](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/plugins/kicker/kicker.cpp#L164-L209), SHA `ac6458a41b03088325e4962ae65445f25837902a90e8f48e0216fb55316cdfc7`, enlaza el corte a su envolvente programada cuando esta termina antes que el gate; el ensayo comprueba cuándo ocurre en el audio, no asume una duración a partir del mando.

Los casos aislados toman el primer comando de pistas 3, 8, 48, 50. La prueba musical toma los 24 comandos de la frase original de pista 8 desde tick 3072. Se usa una pista recortada con 48 ticks de preroll, envío directo (sin FX del proyecto), mismo reloj 128 BPM/48 PPQ, mismo instrumento, velocidad y alturas; se conserva el generador de acordes nativo del lead (24 son **comandos**, no el número de voces generadas). Se alteran las duraciones de comando, no sus ataques, salvo el control explícito dos gates vs uno sostenido. WAV float32 estéreo a 44.100 Hz, sin normalización. Comparar PCM completo, no metadatos de cabecera. Los bloques siguientes reconstruyen localmente los vectores, sin redistribuir proyecto, MIDI o WAV. Guardar debajo de `buzzer90/`, junto a `lmms-intake-cut70/` como en el kit; ejecutar con Python 3.12.16/NumPy 2.3.5/SciPy 1.17.0: `python buzzer90/prepare.py && bash buzzer90/render.sh && OPENBLAS_NUM_THREADS=1 python buzzer90/measure.py`.

## Observaciones

- **Frase de 24 comandos:** 16 gates de 36 ticks y ocho de 24. Sustituir solo los de 36 por 24, o sustituir los 24 gates completos por 12 ticks, produjo **los mismos 495.872 pares estéreo**, en dos ejecuciones independientes de cada condición. SHA de PCM `2aae7f845e92062c23c396abf0ab6dac20931997890021e72427842a87c6acf7`. Las diferencias de comando al llevar a 12 ticks son de **117,1875 o 234,375 ms**.
- **Controles:** en las notas aisladas de esa voz, los gates de 12, 24, 36, 72 y 96 ticks fueron todos idénticos entre sí (soporte hasta +117,645 ms), pero 6 frente a 96 cambió 2.815 tramas (RMS residual 26,62 % respecto al gate más largo). Controles de pistas 3 y 48: solo 72/96 son indistinguibles de las duraciones ensayadas. En pista 50 ningún par tiene PCM idéntico. Duración operativa definida como última ventana RMS centrada de 5 ms sobre −45 dB del pico propio, no audibilidad.
- **Reataque comprobable en la misma voz:** dos gates contiguos de 36 ticks y un gate único de 72 con misma altura y velocidad dieron PCM distinto: 5.039 tramas, primera diferencia a +357,395 ms del primer comando (segundo comando teórico a +351,563 ms). Así, acortar los comandos sin tocar ataques puede ser invisible mientras que eliminar el segundo ataque sí cambia el audio.
- **No tratar un test inestable como vector de oro:** la frase capada a 6 ticks sí difiere del original, pero solo 29 de los primeros 30 pares de renders repitieron exactamente; la excepción fue esa frase. Se repitió esta variante cuatro veces en serie: seis ejecuciones dieron cuatro hashes PCM distintos; los cambios entre repeticiones son localizados y su causa queda abierta. Queda fuera de cualquier conclusión bit a bit. Evidencia `5ab2c9e7987d6a364acb70f57c218154e56fcdd8fe07f5ef9ff67843988dc884`.

**Consecuencia para aceptación.** Con la tolerancia de nota completa `máx(50 ms, 0,2 × duración)`, los intervalos válidos de final del gate nativo y del gate de 12 ticks son disjuntos para cada uno de los 24 comandos. Por tanto, ninguna transcripción basada solo en el mismo audio puede satisfacer ambos juegos de finales con precisión y sensibilidad perfectas. Duplicar eventos para acertar ambas duraciones añadiría falsos positivos. No alterar o descartar referencias originales, ni usar sus tiempos en un algoritmo. Informar por separado final del comando, soporte observado y final audible; si solo se dispone de audio, no marcar como confirmado el MIDI Note Off de estos casos. No extrapolar a todas las voces de Kicker, a grabaciones o al FM-1. No es una regla automática, ni estimación de un preset, ni autorización de consenso.

Plan congelado `1b9f5e63dd3543a7b6a58ddeba3824fbe8958eb76781e65b43a1892faa6d10b3`; informe de pares `3af5c218b1971eb7260f48afe3c1da57f434f2eb383332287848653ad68d3b09`.

**Control independiente con los tres motores.** Ambos PCM, procesados por separado y sin exponer las referencias a los motores, dieron las mismas salidas dentro de cada motor: Basic Pitch 0.4.0/ONNX Runtime 1.20.1 CPU, 24 eventos (0,35–0,36 s, pico 233–248 MiB); Dettato 2.0.1/Torch 2.7.1 CPU, 24 eventos y paridad crudo/reparado/agrupado entre ambos renders (78,34–78,46 s, 1582–1595 MiB); v2.77 de referencia en estéreo a 128 BPM, 21 eventos (9,58–9,59 s, ~398 MiB). Offsets de salida y eventos completos idénticos por motor, no entre motores. Son recuentos de emisiones, no TP/FP/FN ni cobertura correcta. Preparación y umbrales de motor como en el kit LMMS, con tempo 128; NumPy 2.2.6 en inferencia, guardia Python contra conexiones. Prueba de 24 ventanas disjuntas y hashes de salida: `71bb96a2ce2eb4a7d6ab497ab867e22542c2448129b5c100e7e78d75a8f6ca3d`.

### `buzzer90/prepare.py`

```python
from pathlib import Path
import copy, hashlib, json, zlib, xml.etree.ElementTree as ET
P=Path(__file__).resolve().parent
r=P.parent/'lmms-intake-cut70/squashfs-root/usr/share/lmms/projects/demos/Jousboxx-BuzzerBeater.mmpz'
h=lambda data:hashlib.sha256(data).hexdigest()
raw=r.read_bytes();assert h(raw)=='7ad6909f877a605823280b9b1583bdb401ed05c582a1c3f5a56eaa2bb8eb8e93'
x=ET.fromstring(zlib.decompress(raw[4:]));head=x.find('head');assert head.get('bpm')=='128'
tracks=x.findall('./song/trackcontainer/track')
manifest={'hypothesis':'Independent of early host Note Off, LMMS Kicker self-releases after the programmed envelope length. When neither command would cut it earlier, different gate lengths may give identical PCM. Intervene only on command length, keep same patch and time.',
 'source_rev':'94363be152f526edba4e884264d891f1361cf54b','source_sha256':h(raw),'script_sha256':h(Path(__file__).read_bytes()),'license':'CC BY-SA 4.0','bpm':128,'ppq':48,'sr':44100,'track_indices':[3,8,48,50],
 'analysis':'two bit-exact replicates per condition; compare every sample; for each isolated patch report residuals and last -45dB RMS support using local 5 ms centered window; full phrase compare all sample pairs and preserve starts or explicit reattack alternative',
 'cases':{}}
def save(tag,ji,patterns):
 q=tracks[ji];i=q.find('instrumenttrack')
 assert i.find('instrument').get('name')=='kicker'
 y=ET.Element(x.tag,x.attrib);y.append(copy.deepcopy(head));s=ET.SubElement(y,'song'); c=ET.SubElement(s,'trackcontainer',type='song'); t=ET.SubElement(c,'track',type='0',name='causal-only')
 it=copy.deepcopy(i);it.set('fxch','0')
 t.append(it);cl=ET.SubElement(t,'pattern',pos='0',len='960',name='causal',type='1',muted='0',steps='16');cl.extend(patterns)
 b=b'<?xml version="1.0"?>\n<!DOCTYPE lmms-project>\n'+ET.tostring(y)
 (P/(tag+'.mmp')).write_bytes(b)
 knob=it.find('instrument/kicker')
 manifest['cases'][tag]=dict(track=ji,commands=[dict(key=int(n.get('key')),pos=int(n.get('pos')),length=int(n.get('len')),volume=int(n.get('vol')),pan=int(n.get('pan'))) for n in patterns],
   decay_parameter=knob.get('decay') or knob.find('decay').get('value'), chord=it.find('chordcreator').attrib,sha256=h(b))
def pick(ji):
 q=tracks[ji]
 lists=[p for p in q.findall('pattern') if len(p.findall('note')) and p.get('muted')=='0']
 return min(lists,key=lambda z:int(z.get('pos')))
for ji in manifest['track_indices']:
 n=copy.deepcopy(pick(ji).find('note'));n.set('pos','48')
 for length in (6,12,24,36,72,96):
  n=copy.deepcopy(n);n.set('len',str(length));save(f't{ji}-g{length}',ji,[n])
for tag,lmax in [('native',None),('cap24',24),('cap12',12),('cap06',6)]:
 pp=pick(8); assert int(pp.get('pos'))==3072 and len(pp.findall('note'))==24
 ns=[]
 for elt in pp.findall('note'):
  n=copy.deepcopy(elt)
  n.set('pos',str(48+int(n.get('pos'))))
  if lmax:n.set('len',str(min(int(n.get('len')),lmax)))
  ns.append(n)
 save(f'lead-{tag}',8,ns)
pp=pick(8);a,b=pp.findall('note')[:2]
assert a.get('key')==b.get('key') and a.get('len')==b.get('len')=='36' and b.get('pos')=='36'
a,b=copy.deepcopy(a),copy.deepcopy(b);a.set('pos','48');b.set('pos','84')
save('lead-two',8,[a,b]);j=copy.deepcopy(a);j.set('len','72');save('lead-held',8,[j])
(P/'plan.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
```

### `buzzer90/render.sh`

```bash
#!/bin/bash
set -euo pipefail
export QT_QPA_PLATFORM=offscreen
P=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$P/../lmms-intake-cut70/squashfs-root" && pwd)
cd "$R/usr/share/lmms"
for t in "$P"/*.mmp; do printf '%s\n' "$t"; done | xargs -P 3 -I '{}' bash -c 'set -e; R="$1"; t="$2"; for pass in a b; do "$R/AppRun" render "$t" -f wav -a -s 44100 -x 1 -o "${t%.mmp}-$pass.wav" >"${t%.mmp}-$pass.log" 2>&1; done' -- "$R" '{}'
```

### `buzzer90/measure.py`

```python
from pathlib import Path
import hashlib,json,numpy as np
from scipy.io.wavfile import read
P=Path(__file__).parent
h=lambda b:hashlib.sha256(b).hexdigest()
M=json.loads((P/'plan.json').read_text())
D={};S={};R={}
for tag,b in M['cases'].items():
 assert h((P/(tag+'.mmp')).read_bytes())==b['sha256']
 a=[]
 for k in 'ab':
  sr,x=read(P/(tag+'-'+k+'.wav'))
  assert sr==44100 and x.dtype==np.float32 and x.ndim==2 and x.shape[1]==2 and np.isfinite(x).all()
  a.append(x)
 assert len(a[0])==len(a[1]),tag
 d=a[0].astype(float)-a[1]
 R[tag]={'exact':bool(np.array_equal(*a)),'changed_frames':int(np.count_nonzero(np.any(d!=0,axis=1))),
 'b_pcm_sha256':h(a[1].astype('<f4').tobytes()),'relative_rms':float(np.linalg.norm(d)/np.linalg.norm(a[0]))}
 D[tag]=a[0]
 y=np.sqrt(np.convolve(np.square(a[0].astype(float)).mean(axis=1),np.ones(221)/221,'same'))
 ini=b['commands'][0]['pos']*60/(128*48)
 A=np.flatnonzero(y>=y.max()*10**(-45/20));assert len(A)>10 and abs(a[0]).max()>.0001
 S[tag]={'pcm_sha256':h(a[0].astype('<f4').tobytes()),'frames':len(a[0]),'stereo_peak':float(abs(a[0]).max()),
 'first_support_ms_rel_first_gate':round(1000*(A[0]/sr-ini),6),'last_support_ms_rel_first_gate':round(1000*(A[-1]/sr-ini),6)}
def compare(a,b):
 x,y=D[a],D[b]
 assert len(x)==len(y),(a,b,len(x),len(y))
 d=x.astype(float)-y
 J=np.flatnonzero(np.any(d!=0,axis=1));t=M['cases'][a]['commands'][0]['pos']*60/(128*48)
 return dict(verified_exact=not len(J) and R[a]['exact'] and R[b]['exact'],replays_verified=R[a]['exact'] and R[b]['exact'], exact=not len(J),first_difference_ms_rel_start=round(1000*(J[0]/44100-t),6) if len(J) else None,residual_rms_relative_to_b=round(float(np.linalg.norm(d)/np.linalg.norm(y)),9))
isolated={}
for j in M['track_indices']:
 g=(6,12,24,36,72,96); isolated[str(j)]={f'{a}/{b}':compare(f't{j}-g{a}',f't{j}-g{b}') for a in g for b in g if b>a}
phrase={g:compare('lead-native','lead-'+g) for g in ('cap24','cap12','cap06')}
contrast=compare('lead-two','lead-held')
plan_sha=h((P/'plan.json').read_bytes())
res=dict(plan_sha256=plan_sha,script_sha256=h(Path(__file__).read_bytes()),both_renders_exact=sum(r['exact'] for r in R.values()),replay=R,cases=S,isolated=isolated,phrase=phrase,gate_vs_held=contrast)
(P/'report.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
print(json.dumps({'identical_gate_pairs':{j:[x for x,v in a.items() if v['exact']] for j,a in isolated.items()},'phrase':phrase,'gate_vs_held':contrast}))
```

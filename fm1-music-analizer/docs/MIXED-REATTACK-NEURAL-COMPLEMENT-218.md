# MIXED-REATTACK-NEURAL-COMPLEMENT-218

**Resultado: FAIL para YourMT3+ como testigo complementario de ataque en este control.** No propone ninguna recuperación y añade candidatos erróneos en modulación. No se abrió una reserva musical. Se conserva el baseline, `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo congelado

Probar si una arquitectura neuronal secuencial aporta **algún ataque válido no visto por Dettato GROUPED** en tres mezclas con bajo de 110 Hz (MIDI 45), una voz musical competidora y cinco golpes de bombo. Los tres negativos son un solo ataque con AM, con eco filtrado o con FM y modulación de filtro, con las mismas interferencias. Antes de inferir se exigió ≥1 ataque exclusivo correcto de YourMT3+ y cero falsas propuestas adicionales frente al baseline en los negativos, solo para pasar a reserva. No unión ni sustitución del baseline. No se usan referencias, pistas secas o contrafactuales durante la inferencia. Las pistas del generador solo corroboran silencio de la voz objetivo antes de cada nuevo ataque de los positivos, no ausencia de interferencias en el mix.

WAV común: 12 s, 264.600 tramas, mono 22050 Hz PCM16; SHA-256 `2695a67c451b19237347f07ceb50d96688aa0b0e689c0147c0c67921086e5ec4`. Datos PCM SHA-256 `17f771988d03d5feb5f4b1fb9f34ea868ec43e05e711807ae0ba6fdaaa4c8f19`. [Referencias congeladas](MIXED-REATTACK-FROZEN-218.json), SHA-256 `4682e1ace5d04ed5edbbf21ce119ef8554977f31f3cf7a8377ab95fe7b3bf8a9`. Cada proceso recibió la mezcla completa y usó su preprocesamiento fijado; los hashes de PCM de trabajo no se mezclan. Basic Pitch recibió el WAV nativo a 22050; Dettato usó `Audio.at(16000)` (SoXR); YourMT3+ usó `resample_poly(320,441)` en float32. v2.77 stock, BPM 128. No se seleccionó retrospectivamente configuración alguna.

Correspondencia uno a uno por altura exacta, inicio ±50 ms y para nota completa final dentro de máx(50 ms, 20 % de duración). Coste de asignación inferior a 1 exclusivamente para pares admisibles; se usa `linear_sum_assignment` y se descartan aristas inadmisibles. Los finales de referencia son bordes operativos del generador, no MIDI Note Off inferido. Se excluyó la escena entera de eco de **todas** las puntuaciones de nota completa, por falta de un final único admisible. Todas las emisiones tonales entran en la vista tonal; la vista objetivo cuenta solo p45. YourMT3+ emitió una marca de percusión; no se puntuó percusión, dado que Dettato stock se salta ese módulo a 22050 Hz y no hay clase de batería compartida. No es una comparación de precisión global.

## Resultado

TP/FP/FN de inicio y nota completa, respectivamente:

| Motor / etapa | p45: ataque | p45: completa | Tonal: ataque | Tonal: completa |
|---|---:|---:|---:|---:|
| Dettato RAW | 15/15/0 | 12/14/2 | 27/36/0 | 15/38/9 |
| Dettato REPAIR y GROUPED (cada uno) | 15/13/0 | 12/12/2 | 27/24/0 | 21/22/3 |
| Basic Pitch | 15/9/0 | 1/19/13 | 24/22/3 | 5/33/19 |
| YourMT3+ | 15/11/0 | 12/10/2 | 20/14/7 | 15/13/9 |
| Maestro v2.77 en lectura | 9/0/6 | 9/0/5 | 13/7/14 | 9/9/15 |

Los 12 ataques positivos objetivo ya estaban en GROUPED, Basic Pitch y YourMT3+. YourMT3+ no añadió identidades correctas de ataque ni de nota completa para p45 y añadió 2 falsos candidatos que no estaban en GROUPED en AM/FM. Basic Pitch coincidió en los ataques objetivo pero solo conservó 1 de 14 notas objetivo completas admisibles. v2.77 acertó exclusivamente el final de la nota sostenida con AM, pero no acertó 4 identidades completas de reataque que GROUPED sí detectó; no es una regla transferible. **Control positivo de REPAIR**: añadió 6 identidades completas correctas de la voz competidora, preservó todas las correctas de RAW y no eliminó ningún ataque correcto. Reemplazar REPAIR indiscriminadamente por RAW empeoraría el resultado.

CPU AMD EPYC 9V74, Python 3.12.16; carga más inferencia/exportación 1,53+72,33 s y 1.589 MiB Dettato; 0,25+16,77 s y 349 MiB BP (incluye primera carga de audio); 8,00+1,52 s y 811 MiB YourMT3+; 10,16 s y 405 MiB v2.77. Una ejecución por motor, con procesos temporalmente compartidos: no es un ranking de latencia. El detalle por escena, abstenciones implícitas (no se generaron propuestas), métricas y hashes de trabajo están en [evidencia 218](MIXED-REATTACK-EVIDENCE-218.json), SHA-256 `50cd47a3defa356e7524701c1db518a19cf86918b6a68e6f069d3a3317a79caa`.

Dependencias: NumPy 2.3.5 y SciPy 1.17.0 en generación y puntuación, Basic Pitch 0.4.0/ORT 1.20.1, Dettato 2.0.1/Torch 2.7.1 CPU, YourMT3+ local (contrato y hash de pesos en [215](FOUR-GATED-ATTACKS-213-215.md), Transformers 5.13.1 con tokenizers 0.22.2 y safetensors 0.8.0). [Código Basic Pitch](https://github.com/spotify/basic-pitch) y [código Dettato](https://github.com/kobimusic/dettato): Apache-2.0; [modelo YourMT3](https://huggingface.co/mimbres/YourMT3/tree/e45ebd70398682d54b7bb1901a5216e18f3b1824): licencia declarada en tarjeta. No se transfieren pesos ni código del maestro. **Rollback**: ninguno: se conservaron los motores sin cambios. Siguiente paso: abordar una omisión común al baseline en un banco real con realización acreditada, o medir separación neuronal localizada por ataque y artefactos, no repetir una prueba de discriminación que el baseline ya resuelve.

## Reproducción del control sintético

Plan congelado (una LF; SHA-256 `e0737700ab1a86138cadf45604ace94bb62e338c86689b5400a9f66de80c9e2e`):

```json
{"id":"MIXED-REATTACK-NEURAL-COMPLEMENT-218","scope":"desarrollo sintético, no reserva musical","hypothesis":"Una representación secuencial multifuente puede aportar ataques corroborados de igual altura que el baseline Dettato pierde con interferencia. Un modelo alternativo solo se considera testigo, nunca se añade una nota por unión.","entry":"únicamente mezcla PCM16 por escena, separada por silencio; sin stems ni referencias en motores","matching":{"pitch":"MIDI exacto","onset_abs_s":0.05,"offset_tolerance":"max(0.05 s, 20% duración de referencia)","identity":"uno a uno; detectores separados, no se importan sus finales","target_view":"pitch 45 only; evaluate every emission as separate view; unpitched percussion not exhaustively annotated"},"accept_to_reserve":"al menos un inicio exclusivo real de YourMT3+ en escena P no acertado por Dettato GROUPED, cero nuevos ataques del objetivo en N que no estén en baseline; no autoriza edición","negatives":"sostenido con AM, eco filtrado, sostenido con FM y modulación de filtro; control de percusión y voz interferente presente en todas las escenas","reference_end":"extremo de la envolvente del generador en positivos, no inferencia de comando MIDI; en eco solo se mide el inicio fuente y no se evalúa nota completa","constraints":"No ajustes sobre la partición; si pasa, tomar posterior reserva de otro productor/cadena. No declarar precisión global ni habilitar corrector; confidence:null/BLOCKED_FOR_SELECTION."}
```

Generador propio `gen218.py` (CC0 1.0, una LF; SHA-256 `0c6dcbc954351109b7e9596d3d0dd16469bb1dc5f51d9cb1bacbe207b9ac4afa`). Ejecutar `OPENBLAS_NUM_THREADS=1 python gen218.py` junto a `PLAN-218.json`; comprobar WAV, PCM y manifiesto antes del ensayo. No se publica archivo WAV.

```python
import hashlib,json,wave
from pathlib import Path
import numpy as np
from scipy.signal import lfilter
sr=22050
size=sr*2
names=('gates','velocity','bright','am','filtered_echo','fm_filter')
a0=.28
starts=(.28,.47,.66,.85)
sha=lambda b:hashlib.sha256(b).hexdigest()
t=np.arange(size)/sr
def v(s,d,f,amp,hs,fm=0,am=0,filterenv=False):
    a=round(s*sr); n=round(d*sr)
    u=np.arange(n)/sr
    th=2*np.pi*f*u+fm*np.sin(2*np.pi*6.3*u)
    e=np.minimum(1,u/.010)*np.clip((d-u)/.023,0,1)
    if am:e*=1-am*(.5-.5*np.cos(2*np.pi/0.19*u))
    z=np.zeros(size)
    z[a:a+n]=amp*e*sum(h*np.sin(k*th)*((.62+.38*np.cos(2*np.pi*u/.19)) if filterenv and k>1 else 1) for k,h in enumerate(hs,1))
    return z
def kick(s):
    a=round(s*sr); n=round(.18*sr); u=np.arange(n)/sr
    z=np.zeros(size)
    z[a:a+n]=.22*np.exp(-30*u)*np.sin(2*np.pi*(41*u+75*(1-np.exp(-43*u))/43))
    return z
def le(x):return np.rint(np.clip(x,-1,32767/32768)*32768).astype('<i2').tobytes()
def gz(notes):
    return sum(v(s,d,110,amp,hs) for s,d,amp,hs in notes)
out=[]; bank=[]
for j,name in enumerate(names):
    f=np.array([.094,.083,.073,.182])
    hs=(1,.38,.20,.14)
    if j<3:
        if j==2:hs=(.58,.65,.3,.2)
        amps=[.14]*4 if j!=1 else [.17,.086,.13,.076]
        notes=list(zip(starts,f,amps,[hs]*4)); z=gz(notes)
        targets=[(45,a,a+d) for a,d,_,_ in notes]
    elif j==3:
        d=.76;z=v(a0,d,110,.14,hs,am=.83);targets=[(45,a0,a0+d)]
    elif j==4:
        d=.13; dry=v(a0,d,110,.14,hs);z=dry.copy()
        for k in (1,2,3):
            off=round(k*.19*sr); echo=lfilter([.23],[1.,-.77],dry[:-off]);z[off:]+=(.72**k)*echo
        targets=[(45,a0,a0+d)]
    else:
        d=.76;z=v(a0,d,110,.14,hs,fm=.42,filterenv=True);targets=[(45,a0,a0+d)]
    pitched=v(.36,.44,146.83238396,.085,(1,.24,.31))+v(.79,.43,146.83238396,.070,(1,.24,.31))
    ks=sum(kick(s) for s in (.27,.47,.65,.855,1.14))
    assert np.max(np.abs(z+pitched+ks))<1
    if j<3:
        for i,s in enumerate(starts):
            o=round(s*sr)
            assert le(z[o-220:o])==bytes(440)
            assert np.max(np.abs(z[o:o+441]))>.01
    pcm=le(z+pitched+ks);out.append(pcm)
    bank.append(dict(name=name,region=[j*2,(j+1)*2],case='positive' if j<3 else 'negative',mix_pcm_sha256=sha(pcm),dry_target_pcm_sha256=sha(le(z)),target=targets,other_pitched=[(50,.36,.8),(50,.79,1.22)],full_target_admitted=j!=4))
raw=b''.join(out)
p=Path('mixed218.wav')
with wave.open(str(p),'wb') as w:w.setparams((1,2,sr,len(raw)//2,'NONE','not compressed'));w.writeframes(raw)
Path('freeze218.json').write_text(json.dumps(dict(plan_sha256=sha(Path('PLAN-218.json').read_bytes()),gen_sha256=sha(Path(__file__).read_bytes()),length_samples=len(raw)//2,sample_rate=sr,wav_sha256=sha(p.read_bytes()),pcm_sha256=sha(raw),bank=bank),sort_keys=True,indent=2)+'\n')
```

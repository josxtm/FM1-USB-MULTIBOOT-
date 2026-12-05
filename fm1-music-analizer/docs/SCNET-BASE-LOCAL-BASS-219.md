# SCNET-BASE-LOCAL-BASS-219: separación neuronal como testigo local

**Estado técnico: PASS (inferencia local repetible). Estado musical: FAIL para avanzar al decodificador o a reserva.** El stem estimado reduce el error, pero 12/12 ventanas realmente silenciosas del bajo contienen energía atribuida al bajo por encima del criterio congelado. No sustituir el audio original ni usar su salida como prueba de identidad, ataque, final o familia.

## Modelo y procedencia

[SCNet](https://arxiv.org/abs/2401.13276) usa espectrograma complejo, compresión por bandas y bloques recurrentes de doble trayectoria. El [config oficial fijado](https://github.com/starrytong/SCNet/blob/5d95bf96b19c3eede63248d171efeca8e3abb948/conf/config.yaml) usa 44.100 Hz, 2 canales, FFT 4096 (92,9 ms), salto 1024 (23,2 ms), cuatro salidas (bajo/percusión/otros/voces). El salto no certifica resolución de transcripción. No predice notas, octavas, reataques, roles ni instrumentos finos. La entrada mono 22050 Hz de 218 se duplicó y remuestreó en la ruta nativa, sin inventar información estéreo. La inferencia stock normaliza respecto a la mezcla, y revierte esa escala; ello no es una recomendación de normalización universal.

[Revisión exacta del código](https://github.com/starrytong/SCNet/tree/5d95bf96b19c3eede63248d171efeca8e3abb948) (MIT): archivo codeload SHA-256 `d1bea4549db9175a2948dad38dc3e9727b0bfc64964da14c93d1deb8f5f891f3`, config `bc16895f69551cd8becbba384ae33e6e615a4792649b866036884f4a9a4bb4b0`. Se descargó **el checkpoint base indicado en el README oficial**, no el *large*, no MSST ni una conversión: SHA-256 calculado `f8aff3bc8dd816aad392800d9d69519add719a2fbd22550af6f8cb2138d25ff5`. El autor [aclara MIT para los pesos oficiales](https://github.com/starrytong/SCNet/issues/35). Eso no extiende derechos sobre grabaciones de [MUSDB18](https://sigsep.github.io/datasets/musdb.html) ni confirma todo el entrenamiento de este SHA, ni aplica a checkpoints de terceros. No se distribuye el checkpoint ni audio.

## Ensayo congelado y resultado

Sobre el [WAV de desarrollo 218](MIXED-REATTACK-NEURAL-COMPLEMENT-218.md), mezcla completa como única entrada, se fijó antes de inferir: mediana de reducción de error después de cada ataque ≥3 dB en las tres escenas positivas y RMS absoluto del stem de bajo ≤0,003 FS en cada uno de los 12 huecos de los 10 ms previos. Se reconstruyeron secos **solo para evaluar** después de inferir y se comprobó que la mezcla reconstruida coincide byte a byte con PCM 218.

| Positivo | Reducción mediana del error en los 40 ms posteriores | Mayor RMS previo del stem de bajo |
|---|---:|---:|
| Gates | 4,93 dB | 0,07513 FS |
| Velocidad variable | 5,01 dB | 0,07531 FS |
| Bajo brillante | 4,91 dB | 0,07440 FS |

La separación reduce el error de señal cerca de los ataques, pero **los 12 huecos** exceden el límite (mínimo 0,01030 FS). La energía puede ser interferencia que el modelo atribuyó a bajo; no se ha atribuido a un mecanismo exclusivo. En negativos AM, eco filtrado y FM/filtro baja el error global 2,20, 2,14 y 1,22 dB, respectivamente, sin certificar si el stem separa un ataque de un efecto. La recombinación dejó 0,002423 FS RMS de residuo frente a la mezcla. Dos procesos independientes, misma semilla 219 y CPU: hashes de los cuatro stems y métricas por escena idénticos. Carga 1,15 s; inferencia 6,41–6,55 s; RSS máximo 972–988 MiB. No se abrió una reserva ni se calcularon TP/FP/FN de notas: falló la puerta acústica previa. No habilitar correcciones; `confidence:null/BLOCKED_FOR_SELECTION`. Rollback: no integrar este testigo.

## Reproducción

Python 3.12.16/NumPy 2.2.6/SciPy 1.17.0, Torch 2.7.1+cpu, accelerate 1.10.1, julius 0.2.7, ml-collections 1.1.0, PyYAML 6.0.3, SoundFile 0.13.1. Red denegada por audit hook de Python durante la prueba, no una prueba de instalación offline desde cero ni de seguridad de sistema. Android/ARM64 no probado. El log de upstream divide las tramas ya remuestreadas por la frecuencia original y muestra 24 s; el WAV y medición correcta corresponden a **12 s**.

Usar ruta `scnet219/{src,scnet-src.tgz,base.th,plan.json,run219.py}` con generador, WAV y manifiesto 218 en el directorio padre. Ejecutar `PYTHONPATH=./scnet219/src TORCH_FORCE_WEIGHTS_ONLY_LOAD=1 ACCELERATE_USE_CPU=true CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 python scnet219/run219.py` en el entorno fijado. El controlador recibe el SHA del modelo y no permite inferencia remota. [Evidencia 219](SCNET-BASE-LOCAL-BASS-EVIDENCE-219.json), SHA-256 `b8fc678f46e3291ad72efed0193134a52a8883b572106783b3acef0a81e829af`.

Plan (una LF; SHA-256 `f3b8515854b372ac95edeb76768084bfb479d2d9c65a1460771ff99f99e1db02`):

```json
{"id":"SCNET-BASE-LOCAL-BASS-219","hypothesis":"Si la estimación de bajo aporta evidencia complementaria, debe reducir el error de señal en regiones de reataque con interferencias sin inventar soporte local en huecos realmente secos. No se puntúan notas sobre stems estimados en esta puerta.","inputs":"exact same 218 WAV, stock mono duplicate/resample 44100 internally, no stems to model","pin":"upstream 5d95bf96b19c3eede63248d171efeca8e3abb948, f8aff3bc8dd816aad392800d9d69519add719a2fbd22550af6f8cb2138d25ff5 official base","execution":"CPU 2 threads, stock normalization/OLA, python random seed 219; order fixed; force weights_only","metric":"RMS in 40 ms immediately after each positive onset and 10 ms immediately before same onset; no gain renormalization/correlation alignment; recombined output residual; processing wall time and maximum RSS","criterion":"before any reserve or note decoder, all three positive regions must improve median attack-window error RMS by at least 3 dB vs raw mixture and all 12 pre-attack silent bass windows must have estimated bass RMS <=0.003 FS; additionally report negative AM/FM/filtered echo signal preservation/error without quantizing notes; any failure means no deployment","reserve":"not opened at technical development gate; no repeat threshold tuning","safety":"strictly synthetic generation and local model; no redistribution of model/audio; no production edits; confidence:null; BLOCKED_FOR_SELECTION"}
```

Controlador QA propio (CC0 1.0; una LF; SHA-256 `3674f286e94bbfe9f17523e713c0c751abf78596d763f4deeb03aca92d9db798`):

```python
import hashlib,json,math,random,resource,sys,time,wave
from pathlib import Path
import numpy as np
P=Path(__file__).parent.resolve()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
F=json.loads((P.parent/'freeze218.json').read_text())
wav=P.parent/'mixed218.wav'
pin='f8aff3bc8dd816aad392800d9d69519add719a2fbd22550af6f8cb2138d25ff5'
assert sha(P/'base.th')==pin and sha(wav)==F['wav_sha256']
assert sha(P/'plan.json')=='f3b8515854b372ac95edeb76768084bfb479d2d9c65a1460771ff99f99e1db02'
def no_net(event,args):
    if event=='socket.connect':raise RuntimeError('No network during test')
sys.addaudithook(no_net)
with wave.open(str(wav),'rb') as w: x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f4')/32768.
random.seed(219)
t=time.monotonic()
import torch,yaml
from scnet.SCNet import SCNet
from scnet.inference import Seperator
assert not torch.cuda.is_available()
torch.set_num_threads(2);torch.set_num_interop_threads(1)
cfg=yaml.safe_load((P/'src/conf/config.yaml').read_text())
m=SCNet(**cfg['model']).eval()
sp=Seperator(m,P/'base.th')
load=time.monotonic()-t
t=time.monotonic()
y,sr=sp.separate_music_file(x.copy(),22050)
elapsed=time.monotonic()-t
assert set(y)=={'bass','drums','other','vocals'}
assert all(v.shape==x.shape and np.isfinite(v).all() for v in y.values()) and all(v==22050 for v in sr.values())
# Dry components are reconstructed only after separation, solely for evaluation.
g=P.parent/'gen218.py'
assert sha(g)==F['gen_sha256']
gen=g.read_text().split("raw=b''.join(out)")[0]
gen=gen.replace('out=[]; bank=[]','out=[]; bank=[]; eval_dry_tracks=[]').replace('pcm=le(z+pitched+ks);out.append(pcm)','pcm=le(z+pitched+ks);out.append(pcm);eval_dry_tracks.append(le(z))')
scope={}
exec(compile(gen,str(g),'exec'),scope)
assert hashlib.sha256(b''.join(scope['out'])).hexdigest()==F['pcm_sha256']
dry=np.frombuffer(b''.join(scope['eval_dry_tracks']),'<i2').astype('f4')/32768.
rms=lambda v:float(np.sqrt(np.mean(np.asarray(v,'f8')**2)))
ssr=lambda raw,sep:20*math.log10(raw/max(sep,1e-14))
stats=[]
for row in F['bank']:
    a,b=[round(s*22050) for s in row['region']]
    d=dry[a:b];u=x[a:b];v=y['bass'][a:b]
    z={'name':row['name'],'class':row['case'],'dry_rms_fs':rms(d),'mix_error_rms_fs':rms(u-d),'bass_error_rms_fs':rms(v-d),'bass_rms_fs':rms(v),'same_time_error_improvement_db':ssr(rms(u-d),rms(v-d))}
    if row['case']=='positive':
        cases=[]
        for _,s,_ in row['target']:
            k=round(s*22050); win=slice(k,k+882);pre=slice(k-220,k)
            assert not np.any(d[pre])
            cases.append({'time_s':s,'pre_rms_fs':rms(v[pre]),'attack_improvement_db':ssr(rms(u[win]-d[win]),rms(v[win]-d[win]))})
        z.update(attack_windows=cases,max_pre_rms_fs=max(q['pre_rms_fs'] for q in cases),median_attack_improvement_db=float(np.median([q['attack_improvement_db'] for q in cases])))
    stats.append(z)
pos=[r for r in stats if r['class']=='positive']
gate=all(r['max_pre_rms_fs']<=.003 and r['median_attack_improvement_db']>=3 for r in pos)
out={'id':'SCNET-BASE-LOCAL-BASS-219','plan_sha256':sha(P/'plan.json'),'runner_sha256':sha(__file__),'official_weights_sha256':pin,'upstream_commit':'5d95bf96b19c3eede63248d171efeca8e3abb948','upstream_archive_sha256':sha(P/'scnet-src.tgz'),'config_sha256':sha(P/'src/conf/config.yaml'),'input_wav_sha256':sha(wav),'input_pcm_sha256':F['pcm_sha256'],'wav_rate':22050,'model_rate':44100,'torch':torch.__version__,'versions':{'numpy':np.__version__,'python':sys.version.split()[0]},'seeds':{'python_random':219},'samples':len(x),'load_s':load,'infer_s':elapsed,'rss_mib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,'recombined_mix_residual_rms_fs':rms(sum(y.values())-x),'stem_pcm_f32le_sha256':{k:hashlib.sha256(np.asarray(v,'<f4').tobytes()).hexdigest() for k,v in y.items()},'scenes':stats,'status':'PASS_TO_NEW_RESERVE_ONLY' if gate else 'FAIL_TO_ADVANCE','confidence':None,'selection':'BLOCKED_FOR_SELECTION','no_note_scoring':True}
with (P/'evidence219.json').open('x') as f:json.dump(out,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
print(out,flush=True)
```

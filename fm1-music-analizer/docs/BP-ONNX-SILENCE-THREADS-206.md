# BP-ONNX-SILENCE-THREADS-206 · Contrato reproducible para Codex

Auditoría 022 · 05/12/2026. **PASS de reproducción causal local**, no certificación multiplataforma. `confidence:null` / `BLOCKED_FOR_SELECTION`. No se cambió el modo de inferencia ni se creó un filtro de producción.

Con el **mismo** modelo, proveedor, PCM y lote 1, cambiar solo la configuración de sesión de ORT de hilos automáticos a intra=2/inter=1 reproduce el salto **0 → 7.480 no finitos**. La diferencia se ve antes de decodificar en los hashes de las activaciones, pero **los no finitos no están en las matrices ONNX**. Aparecen en el ataque inferido al dividir por el máximo de la derivada, que es cero. No se asigna a una capa ni a una operación concreta de ORT. No se detectaron eventos con ninguna configuración: en este vector la diferencia no cambia notas. No implica paridad en audio no nulo.

| Sesión CPU | Lote 1 (no finitos) | Lote 2 | Lote 3 |
|---|---:|---:|---:|
| Hilos por defecto | 0 | 0 | 0 |
| intra=2 / inter=1 | 7480 | 0 | 0 |
| intra=1 / inter=1 | 7480 | 7480 | 7480 |

Protocolo: Python 3.12, NumPy 2.2.6, Basic Pitch 0.4.0, ONNX Runtime 1.20.1 CPU, AMD EPYC 9V74, `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`. Modelo ICASSP 2022 `nmp.onnx`, SHA fijado en el script. 21.830 ceros float32 LE mono / 22.050 Hz sin remuestreo. Generador de PCM `bytes(21830*4)`; SHA `e20dcd7469338722bdf08fafba6aa48ab5d7f0554729232f4092d395daa865e2`. Prefijo de 3.840 ceros y padding final de la ventana hasta 43.844 muestras; hop 36.164. Se repite **la misma** ventana para cada posición del lote artificial y se desenvuelve solamente la primera; los lotes 2/3 no representan dos/tres duraciones de archivo. Salida de ataques inferidos 85×88. El JSON contiene formas, tipos, hashes, recuentos de no finitos de las tres matrices originales y recortadas, denominador y número de eventos. Las matrices originales se regeneran en memoria mediante el controlador para verificar sus hashes; no se distribuyen pesos ni audio. No fijar una variante solo por ocultar NaN. En una comparación futura fijar proveedor, parámetros de sesión, arquitectura, orden y lote antes de inferir.

## Controlador de QA propio
Solo genera silencio y lee el checkpoint local fijado. El código y el resultado no incluyen el modelo, notas ni datos privados. Rollback: retirar este diagnóstico opcional, sin modificar la inferencia.

```python
from pathlib import Path
import numpy as np,onnxruntime as rt,hashlib,importlib.metadata as md,sys,json
from basic_pitch import inference as I,note_creation as nc
h=lambda b:hashlib.sha256(b).hexdigest()
M=Path(sys.argv[1]); mh=h(M.read_bytes())
assert mh=='2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'
def arr(a):
 return dict(shape=list(a.shape),dtype=str(a.dtype),sha256=h(a.tobytes()),nonfinite=int((~np.isfinite(a)).sum()))
x=np.zeros(21830,dtype='<f4');overlap=30*I.FFT_HOP
w=np.asarray([u for u,_ in I.window_audio_file(np.pad(x,(overlap//2,0)),I.AUDIO_N_SAMPLES-overlap)],np.float32)
assert w.shape==(1,43844,1) and not np.any(w)
out=[]
for mode in ('default','threads2x1','threads1x1'):
 opts=rt.SessionOptions()
 if mode!='default':opts.intra_op_num_threads=int(mode[7]);opts.inter_op_num_threads=1
 ses=rt.InferenceSession(str(M),sess_options=opts,providers=['CPUExecutionProvider'])
 for b in (1,2,3):
  z=np.repeat(w,b,axis=0)
  rr=ses.run(tuple('StatefulPartitionedCall:'+str(i) for i in (1,2,0)),{'serving_default_input_2:0':z})
  a={k:I.unwrap_output(t[:1],len(x),30) for k,t in zip(('note','onset','contour'),rr)}
  n=a['note']; dz=np.minimum(n-np.vstack((np.zeros((1,88)),n[:-1])),n-np.vstack((np.zeros((2,88)),n[:-2]))); dz[:2]=0
  with np.errstate(divide='ignore',invalid='ignore'):
   infer=nc.get_infered_onsets(a['onset'].copy(),n.copy())
   events=nc.model_output_to_notes({k:v.copy() for k,v in a.items()},onset_thresh=.5,frame_thresh=.3,min_note_len=11,include_pitch_bends=False)[1]
  out.append(dict(mode=mode,batch=b,input=arr(z),raw={k:arr(t) for k,t in zip(('note','onset','contour'),rr)},unwrap={k:arr(t) for k,t in a.items()},note_positive_diff_max=float(max(0,dz.max())),inferred=arr(infer),stock_events=len(events)))
print(json.dumps(dict(model=mh,basic_pitch=md.version('basic-pitch'),onnxruntime=rt.__version__,numpy=np.__version__,cpu_provider='CPUExecutionProvider',cpu_info=Path('/proc/cpuinfo').read_text().split('model name',1)[1].split('\n',1)[0].split(':',1)[-1].strip(),note_creation_sha=h(Path(nc.__file__).read_bytes()),pcm=arr(x),sample_rate=22050,channels=1,hop=I.AUDIO_N_SAMPLES-overlap,prefix=overlap//2,results=out),indent=2))
```

[Resultado y huellas](BP-ONNX-SILENCE-THREADS-EVIDENCE-206.json): SHA-256 `daa819bda0e9833ede61846da738ad309789e3f99fd75fecd0c4f55c61fd5d37`. Script con LF y salto final SHA-256 `c327b239afe230b984f79020e71ef169545ffbafa28d67d60eed82b6efb4fa99`.

### Aclaración de extracción · 05/12/2026

El bloque Markdown extraído literalmente entre los delimitadores, sin incluirlos, termina en **un** LF: **2.199 bytes**, SHA-256 `d9ef8a43252ac40cc21cef3f8e841184221cc549b79fadffec3d22375491ff55`. El controlador local histórico llevaba una línea vacía adicional: **2.200 bytes**, SHA-256 `c327b239afe230b984f79020e71ef169545ffbafa28d67d60eed82b6efb4fa99`. Se comprobó igualdad byte a byte tras añadir un único byte `0a` al bloque y también la igualdad del AST Python. Para reconstruir la huella histórica, añadir exactamente ese LF. No cambió ningún algoritmo, resultado, dependencia, matriz ni parámetro de 206. Mantener ambos SHA identificados por su representación.

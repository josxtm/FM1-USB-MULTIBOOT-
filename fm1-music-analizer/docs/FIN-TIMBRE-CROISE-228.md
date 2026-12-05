# FIN-TIMBRE-CROISE-228: un timbre fijo no acredita continuidad

**FAIL como testigo de extensión; BLOCKED para aplicar cambios.** Se probó si el perfil relativo de parciales aprendido de la propia mezcla antes del final propuesto distingue una continuación de otra fuente a la misma altura, una cola o un eco. A diferencia del ajuste de periodicidad del [227](MOMO-EARLY-END-CAUSAL-227.md), aquí cada grupo de parciales predice la magnitud del grupo que no vio. Es una comprobación interna, no una segunda fuente de información sobre un comando.

## Entradas, decisión y reserva

Solo PCM, altura candidata y final GROUPED publicado (p52, 1,518100 s en AB y 1,521000 s en ABK). Sin referencias, identificación de instrumento, stems ni contrafactuales para juzgar las mezclas originales. De cada WAV a 44,1 kHz, promedio estéreo, ventanas Hann de 48 ms; resolver continua y ocho pares seno/coseno. Mediana del vector normalizado en −150/−100/−50 ms respecto al final. Para cada centro +40/+80/+120/+160 ms ajustar ganancia por mínimos cuadrados en impares, predecir pares, y a la inversa. Exigir ajuste de ambas mitades ≥0,85, discrepancia ≤3 dB, ambas ganancias con magnitud reconstruida ≥0,002 FS, y dos ventanas consecutivas. Cada mitad requiere norma ≥10 % de la plantilla. No se modifican intervalos ni se supone final de comando.

Plan congelado antes de ejecutar: SHA-256 `14f47bb0785f32f8f646e20d97bc3e6ce791f8f69c1726b708b377d0294aebab`. Momo era desarrollo, no reserva. Los 20 casos sintéticos pareados por brazo son QA diseñado, no productores independientes. Criterio previo: reconocer toda continuación estable, no declarar continuidad de sustain en ningún negativo, dar soporte a ambas mezclas naturales sin activar H/O. No pasó. No se ajustó tras observar resultados.

## Resultados

| Control | Con soporte / total |
| --- | ---: |
| Continuación estable sintética | 20/20 |
| Fin seco | 0/20 |
| Otra voz, misma altura y otro perfil | 0/20 |
| Cola de release sintética, no extensión de gate | 20/20 |
| Eco filtrado con retardo de 200 ms | 11/20 |
| Momo p52 original AB y ABK, con soporte causal 227 | 0/2 |
| Momo medio gate y omisión, con/sin bombo | 0/4 |

Diagnóstico de clase sintética, **no métricas de notas**: 20 TP, 31 FP, 0 FN; precisión 39,22 %, sensibilidad 100 %, F1 56,34 %, cobertura 51/100; 49 abstenciones, sin reserva natural. Que la cola produzca soporte tonal no se considera un error de detección de tonalidad; sí refuta el uso del testigo para extender la nota en vez de abstenerse entre release, eco y sustain. En AB/ABK se abstiene en las cuatro ventanas. Ablación posterior, sin cambiar parámetros: también se abstiene en B aislada y en B−O; el desacuerdo entre mitades llega a 28,88 dB. Por tanto, en este evento quitar el acompañamiento no basta para salvar la plantilla fija. No se propone ajustar los umbrales a Momo. El H−O presenta una ventana aislada positiva que no cumple las dos consecutivas. No se han editado eventos; 0 identidades ganadas y 0 perdidas por intervención, no una prueba de ausencia de regresiones de una regla desplegada.

Reproducir con dos procesos Python, NumPy 2.3.5 y SciPy 1.17.0, x86-64, un hilo BLAS. Ambos emitieron los mismos bytes de evidencia detallada (SHA-256 `862d5a6e1fcd03f38870971d268f82dff73e76ba993ef054fb1ccd3358514bc8`), 0,89–0,94 s y 79,98–80,08 MiB RSS para cálculo y carga de WAV ya renderizados; no es tiempo de inferencia híbrida ni de Raspberry Pi. Los WAV PCM coinciden por SHA con [224](MOMO-PCM-REPRODUCTION-224.md) y [227](MOMO-EARLY-END-CAUSAL-227.md); el aviso RIFF es de metadatos ignorados. Reconstruir las cinco vías conforme a esos cortes usando la distribución oficial LMMS 1.2.2. Licencias de proyecto/muestras según 224; no se redistribuyen WAV, proyectos ni referencias privadas. [Métricas, hashes y vectores generativos](FIN-TIMBRE-CROISE-EVIDENCE-228.json), SHA-256 `3060fd28a225b95f79a20901b18fd3ab1844a62a0a6db0156fe875ed2dba1019`. Código de prueba propio e independiente, no código de los motores ni del maestro. Rollback: descartar cualquier propuesta derivada y conservar stock.

## Reproductor de QA (SHA-256 del bloque con un LF final)

`58c1b35a029480af92608c7b0de6356d635c87d7a31f099d61911ca690a6eee5`. Guardar como `fit228.py` junto a `v2/1-{A,B,K,O,H}.wav` y ejecutar `python fit228.py`. Para la ablación posterior llamar a `witness(b,52,1.5210000276565552)` con el promedio de B, con B−O y con H−O (restar en float64).

```python
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
import hashlib,json,resource,time
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read
FS=44100
H=lambda x: hashlib.sha256(x).hexdigest()
def witness(x,p,end):
    n=round(.048*FS); t=np.arange(n)/FS
    a=2*np.pi*440*2**((p-69)/12)*t[:,None]*np.arange(1,9)
    w=np.sqrt(np.hanning(n))
    A=np.column_stack([np.ones(n),np.sin(a),np.cos(a)])*w[:,None]
    pinv=np.linalg.pinv(A)
    def harmonics(s):
        start=round(s*FS)-n//2
        if start<0 or start+n>len(x): raise ValueError('unsupported frame')
        b=pinv@(x[start:start+n]*w)
        return np.hypot(b[1:9],b[9:17])
    train=np.array([harmonics(end+d) for d in (-.15,-.10,-.05)])
    q=np.median(train/np.maximum(np.linalg.norm(train,axis=1,keepdims=True),1e-15),axis=0)
    folds=(np.arange(8)%2==0,np.arange(8)%2==1)
    if min(np.linalg.norm(q[f]) for f in folds)<.1*np.linalg.norm(q) or not np.any(q):
        return {'supported':False,'frames':[]}
    rows=[]
    for d in (.04,.08,.12,.16):
        h=harmonics(end+d)
        gain=[float(h[f]@q[f]/(q[f]@q[f])) for f in folds]
        err=[float(1-np.linalg.norm(h[~f]-g*q[~f])/max(np.linalg.norm(h[~f]),1e-15)) for f,g in zip(folds,gain)]
        db=float(abs(20*np.log10(max(gain[0],1e-15)/max(gain[1],1e-15))))
        support=min(err)>=.85 and db<=3 and min(gain)*np.linalg.norm(q)>=.002
        rows.append(dict(offset_ms=int(d*1000),fit_min=min(err),gain_split_db=db,supported=bool(support)))
    flags=[r['supported'] for r in rows]
    return dict(supported=any(a and b for a,b in zip(flags,flags[1:])),frames=rows)
def synthetic(seed,arm):
    rng=np.random.default_rng(seed); t=np.arange(FS)/FS; p=int(rng.integers(43,62))
    f=440*2**((p-69)/12); end=.45
    a=np.exp(rng.uniform(-1.5,0,8)); b=a*np.array([3,.5,2,.25,1.8,.4,.15,2])
    basis=np.sin(2*np.pi*f*t[:,None]*np.arange(1,9)+rng.uniform(-np.pi,np.pi,8))
    def gate(on,off,release=.007):
        return np.clip((t-on)/.012,0,1)*np.clip((off+release-t)/release,0,1)
    def line(v):return .08*(basis@v)/v.sum()
    n=.003*rng.normal(size=len(t))
    x=line(a)*gate(.15,.72 if arm=='sustain' else end)
    if arm=='takeover': x+=line(b)*gate(end,.72)
    if arm=='release': x=line(a)*gate(.15,.75)*np.exp(-np.maximum(t-end,0)/.115)
    if arm=='echo':
        echo=line(a*np.exp(-np.arange(8)*.04))*gate(.15,end)
        x+=.50*np.r_[np.zeros(round(.20*FS)),echo[:-round(.20*FS)]]
    return (n+x).astype('<f4'),p,end
def natural():
    from pathlib import Path
    p=Path(__file__).parent
    known={'A':'bcacf6accd24ac55ea4e0149e81f9e77c99ff7f95d5370947821b53df3c39c66','B':'692c88efa2077ba875b223721bdfe5ecb0b8eb0b5ee37f9beddf9cb3f31160df','K':'9d199124aeba7cbe43997c28b565a1633b432c00f5bd02fa53fe7049f54317a0','O':'9d3173ce37906279fce6138f5976e2c867701441c9d99d35c48c7cf4f36ac86a','H':'f4b2cc829eb850974a94b106fe68f696946b23d491c9661b5ef86166bc6f9a21'}
    pcm={}
    for k,sha in known.items():
        rate,x=read(p/'v2'/f'1-{k}.wav')
        assert rate==FS and x.shape==(306688,2) and x.dtype==np.dtype('<f4') and H(x.tobytes())==sha
        pcm[k]=x.astype('f8')
    results={}
    for extra,end in [('',1.5181000232696533),('K',1.5210000276565552)]:
        for b in 'BHO':
            z=sum(pcm[k] for k in ('A'+b+extra)).astype('<f4')
            key='A'+b+extra
            results[key]=dict(pcm_sha256=H(z.tobytes()),end_s=end,**witness(z.mean(axis=1,dtype='f8'),52,end))
    assert results['AB']['pcm_sha256']=='929073212d0d8d42a7f52bd63bfbae2a057782198b27b46f965ad3bc5713b565'
    assert results['ABK']['pcm_sha256']=='529861fec695e15d724866e6078cb6e121b491c9c9ee263c83f91d702fe95b70'
    return results
if __name__=='__main__':
    st=time.perf_counter(); xout={}
    for arm in ('sustain','dry_end','takeover','release','echo'):
        rows=[]
        for seed in range(228000,228020):
            x,p,t=synthetic(seed,arm)
            rows.append(dict(seed=seed,pcm_sha256=H(x.tobytes()),**witness(x,p,t)))
        xout[arm]=dict(support=sum(r['supported'] for r in rows),n=len(rows),vectors=rows)
    agg={'id':'FIN-TIMBRE-CROISE-228','versions':{'numpy':np.__version__},'synth':xout,'momo':natural(),'confidence':None,'selection':'BLOCKED_FOR_SELECTION'}
    open('evidence228.json','w').write(json.dumps(agg,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print({k:v['support'] for k,v in xout.items()}, {k:[r['supported'] for r in v['frames']] for k,v in agg['momo'].items()})
    print('runtime',time.perf_counter()-st,'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
```

**Siguiente hipótesis:** buscar comparaciones entre motores y modelos que aporten eventos verificables en cadena no usada, en vez de seguir ajustando una firma estática. `confidence:null/BLOCKED_FOR_SELECTION`. No se modifica la rama de Codex, la PR, el maestro ni los firmwares.

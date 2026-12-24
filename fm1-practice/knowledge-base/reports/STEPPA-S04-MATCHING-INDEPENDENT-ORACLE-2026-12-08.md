# STEPPA S04-T1 — oráculo independiente de matching
Fecha 2026-12-08 UTC. Prueba ejecutada por el centro, no por DotJos. Alcance sintético: función match de matching.py. No mide reconocimiento acústico ni usa corpus/reserva.
- Fuente #170: ce6f607d0c4b4ec37f1e2bbcfaea4ea7f3b97664, ruta fm1-music-analizer/steppa_s04/matching.py, Git blob 2b93115e97179c6e31e89722cefd8c150760d145; archivo recuperado por conector y reconstruido localmente, git hash-object coincidió exactamente. SHA-256 3a2ae4f9fe67eddfa35f0ef5b1ec3c4f5565837d51677012363fa780abeb472a.
- Entorno local Python 3 con networkx 3.6.1 disponible, no 3.7 fijado por requirements; no sustituye regresión completa en entorno objetivo. El import references se limitó a constante TONAL recuperada de references.py, no utilizada por match. No ejecutar score_view ni inferencia.
- Oráculo independiente: enumerar todas las asignaciones uno a uno posibles incluyendo no asignar referencia, filtrar ataques por tolerancia entera y finales por máximo de 50000us y 1/5 duración (Fraction exacta); ordenar objetivo (-cardinalidad, suma errores de ataque, suma errores de final), seleccionar mínimo lexicográfico de pares entre óptimos. Identificar ambigüedad mediante conjunto de contrapartes posibles, incluyendo ausencia. Comparar resultado completo, FP/FN y ambigüedades con implementación de flujo. Repetir con ambas listas invertidas.
- 600 casos pseudoaleatorios (semilla 20261208, seis combinaciones de attack/complete y tolerancias 0/20000/50000us, 100 por combinación, 0–5 notas por lado); cuatro casos de frontera final 49999/50000/50001/50002us para duración 250005us; doce casos de vacío y empates completos (0/0,0/3,3/0,5/5,5/3,3/5 en ambas vistas).
- Resultado local real: 616/616 casos, 616/616 reordenaciones, cero discrepancias; 0.939s de wall time para el script (incluye oráculo y repetición, no benchmark de rendimiento del producto).
- stdout: {"cases":616,"order_checks":616,"status":"PASS","seconds":0.939,"seed":20261208,"matching_sha256":"3a2ae4f9fe67eddfa35f0ef5b1ec3c4f5565837d51677012363fa780abeb472a"}
- No cambio del motor, modelos, umbrales, permisos, workflows o producto. No S05/S06. T2/T3 continúan bloqueadas. Resultado complementa T1 previamente aceptada; no cambia recuento 4/12. Sin reivindicar exactitud para todos los tamaños/entradas, ni rendimiento de casos densos o versión fijada de networkx.

## Reproducción del oráculo
Ejecutar desde steppa_s04 de #170, con dependencias instaladas por canal autorizado. Código independiente utilizado (sin necesitar datos privados):
```python
import random, time, hashlib, json
from fractions import Fraction
from matching import match

def oracle(ref, pred, tol, full):
    edges={}
    for r,a,b in ref:
        for p,c,d in pred:
            if abs(a-c)>tol: continue
            if full and (b is None or d is None or abs(b-d)>max(50000,Fraction(b-a,5))): continue
            edges[r,p]=(abs(a-c),abs(b-d) if full else 0)
    opts=[]
    def visit(i, used, pairs):
        if i==len(ref):
            opts.append(tuple(sorted(pairs))); return
        r=ref[i][0]
        visit(i+1,used,pairs)
        for p,*_ in pred:
            if p not in used and (r,p) in edges:
                visit(i+1,used|{p},pairs+[(r,p)])
    visit(0,set(),[])
    def objective(ps):
        return (-len(ps),sum(edges[p][0] for p in ps),sum(edges[p][1] for p in ps))
    best=min(map(objective,opts)); optimal=[x for x in opts if objective(x)==best]
    ar=[r for r,*_ in ref if len({dict(x).get(r) for x in optimal})>1]
    ap=[p for p,*_ in pred if len({{b:a for a,b in x}.get(p) for x in optimal})>1]
    return best,min(optimal),sorted(ar),sorted(ap)

def check(ref,pred,tol,full):
    best,pairs,ar,ap=oracle(ref,pred,tol,full)
    a=match(ref,pred,tolerance=tol,full=full)
    actual=tuple((x['reference_id'],x['prediction_id']) for x in a['pairs'])
    obj=(-a['tp'],sum(x['attack_error_us'] for x in a['pairs']),sum(x['end_error_us'] or 0 for x in a['pairs']))
    assert (obj,actual,a['ambiguous_reference_ids'],a['ambiguous_prediction_ids'],a['fp'],a['fn'])==(best,pairs,ar,ap,len(pred)-len(pairs),len(ref)-len(pairs))
    assert a==match(list(reversed(ref)),list(reversed(pred)),tolerance=tol,full=full)

rng=random.Random(20261208); count=0; start=time.perf_counter()
for full in (False,True):
    for tol in (0,20000,50000):
        for i in range(100):
            def rows(prefix):
                out=[]
                for j in range(rng.randrange(6)):
                    onset=rng.choice([0,1,19999,20000,20001,49999,50000,50001,75000,100000,150000])
                    end=None if rng.randrange(7)==0 else onset+rng.choice([0,1,49999,50000,50001,250000,250005,300000])
                    out.append((prefix+str(j),onset,end))
                rng.shuffle(out); return out
            check(rows('r'),rows('p'),tol,full); count+=1
for shift in (49999,50000,50001,50002):
    check([('r',0,250005)],[('p',0,250005+shift)],50000,True);count+=1
for full in (False,True):
    for n,m in [(0,0),(0,3),(3,0),(5,5),(5,3),(3,5)]:
        check([(f'r{i}',0,100000) for i in range(n)],[(f'p{j}',0,100000) for j in range(m)],50000,full);count+=1
print(json.dumps({'cases':count,'order_checks':count,'status':'PASS','seconds':round(time.perf_counter()-start,3),'seed':20261208,'matching_sha256':hashlib.sha256(open('matching.py','rb').read()).hexdigest()}))
```

## Otros gates comprobados
#142 sobre 43d1d4267a48cbfbbefba5bcce6d50e80bbe3791: ambos CI SUCCESS, 48042095983 y 48042096115. #175 CI SUCCESS, #166/#170 sin CI nuevo. Issue #173 sin nuevas evidencias posteriores al dictamen 7514298569. El ZIP S09 no existe en los archivos disponibles de esta sesión; git directo no resuelve github.com. Preflight unshare --net true exit 1 EPERM y nft ausente, no se ejecutó tráfico ni se cambiaron permisos. No repetir estos pasos sin nueva evidencia.
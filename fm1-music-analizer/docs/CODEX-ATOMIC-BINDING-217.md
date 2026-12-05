# CODEX-ATOMIC-BINDING-217: auditoría independiente

**Estado técnico: PASS. Selección musical: BLOCKED.** Auditada la PR #119 en borrador, árbol exacto `fd277576994a212f47f33a9acd083369a7db5d1a`. [CI del commit](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47518439964): SUCCESS; la ejecución independiente fue focalizada, no la suite completa. Archivo `proposal_review.py` SHA-256 `93d84eaa86d7f1bf798d60000e55134e83e89f8eb9ec88a8981abd96c4147cd4`.

## Hipótesis y protocolo

Una evidencia validada para una realización, baseline y edición atómica concretas no debe habilitar otra edición. Se extrajo el árbol del commit, se verificó el SHA del fixture 202, se ejecutó `python -m unittest discover -s tests -p test_proposal_review.py -v` y la misma orden con `test_atomic_vectors_202.py`. Resultado: 7 pruebas nativas y 11 vectores históricos. No cuentan como nueva reserva musical.

Se construyó además un baseline sintético distinto con dos identidades y una edición de reemplazo y eliminación. La lista externa del ensayo admite solo el contexto y digest originales. Los 12 casos independientes comprueban reutilización para otro final; nuevo digest autoemitido no autorizado; otra realización; otro baseline completo; cambios de orden, linaje y evidencia; linaje ausente; sin verificador; respuesta entera; y aislamiento frente a mutaciones del callback. Dos casos positivos quedaron como propuestas diagnósticas, diez abstuvieron. **12/12 preservaron el baseline y ninguno habilitó aplicación automática.**

El digest enlaza campos; no autentica por sí mismo el testigo ni certifica que un final acústico sea correcto. El verificador sintético no debe usarse en producción. La prueba no acredita otras rutas de recuperación, instalación offline completa, identidad Jersey, Android/ARM64 ni v2.78 integrada. Sin ajuste ni activación: `confidence:null`, `BLOCKED_FOR_SELECTION`. Rollback: desactivar el revisor optativo; no hay edición aplicada que deshacer.

[Evidencia QA](CODEX-ATOMIC-BINDING-EVIDENCE-217.json), SHA-256 `1c5a2068bea295a867b170afb317f09ea0e142375d4675fe307a48535b6bb819`.

## Controlador sintético propio

Dependencias: Python 3.12 y módulos de revisión del commit indicado; no usa modelos ni audio. Desde el directorio que contiene `codex/`, `docs/` y `exact.tgz`: `PYTHONPATH=codex python qa217.py`. SHA-256 del siguiente bloque con un LF final: `71b803fa87ece34b76720c9adb133e1259b8aa6341147f0545038bbff4e4b264`. El controlador QA propio se ofrece bajo CC0 1.0; los componentes del repositorio conservan sus licencias.

```python
import copy,hashlib,json
from hybrid import Event
from proposal_review import prepare_review,witness_context
from pathlib import Path
src=lambda name:hashlib.sha256(Path(name).read_bytes()).hexdigest()
ev=lambda s,e:Event(45,s,e,'fixture',track_id='0').export()
B=[{'id':'bass-a','event':ev(.2,.52)},{'id':'bass-b','event':ev(.54,.91)}]
K=dict(wav_sha256='a'*64,trace_sha256='b'*64,baseline_revision='rev-fixture',realization_id='synthetic:01',frames=1000,sample_rate=1000)
H=lambda b:hashlib.sha256(json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
P={'id':'group-a','expected_revision':K['baseline_revision'],'action':'atomic_related_edits','source_stage':'RAW','targets':['bass-a','bass-b'],'operations':[{'operation':'replace','target':'bass-a','subtype':'restore_end','previous':B[0]['event'],'candidate':ev(.2,.68),'lineage':{'RAW':'r7','REPAIR':'r9','GROUPED':'g5'}},{'operation':'remove','target':'bass-b','previous':B[1]['event'],'lineage':{'RAW':None,'REPAIR':'r15','GROUPED':'g7'}}],'candidate_events':[ev(.2,.68)],'evidence':{'method':'fixture allowlist','wav_sha256':K['wav_sha256'],'trace_sha256':K['trace_sha256'],'witness_id':'w-217'}}
ctx,digest=witness_context(P,baseline_sha256=H(B),**K);P['evidence']['binding_sha256']=digest
def allow(c,d):return d==digest and c==ctx
def changed(fn,p=P):
    q=copy.deepcopy(p);fn(q);return q
def variant_end(p):
    p['operations'][0]['candidate']=ev(.2,.7);p['candidate_events']=[ev(.2,.7)]
def rebind(p,base=B,k=K):
    p['evidence']['binding_sha256']=witness_context(p,baseline_sha256=H(base),**k)[1];return p
d2=changed(variant_end)
bg=B+[{'id':'unrelated','event':Event(53,.33,.41,'fixture',track_id='0').export()}]
def mutate(c,d):
    assert allow(c,d);c['operations'][0]['candidate']['pitch']=99;c['acoustic_evidence'].clear();return True
tests=[
 ('positive_bound',P,B,K,allow,'diagnostic_proposed'),
 ('restore_offset_replay',d2,B,K,allow,'abstained_conflict'),
 ('signed_by_self_untrusted',rebind(copy.deepcopy(d2)),B,K,allow,'abstained_conflict'),
 ('different_realization',P,B,{**K,'realization_id':'synthetic:02'},allow,'abstained_conflict'),
 ('different_complete_baseline',P,bg,K,allow,'abstained_conflict'),
 ('operation_order_changed',changed(lambda p:p['operations'].reverse()),B,K,allow,'abstained_conflict'),
 ('lineage_changed',changed(lambda p:p['operations'][0]['lineage'].update(RAW='r8')),B,K,allow,'abstained_conflict'),
 ('lineage_missing',changed(lambda p:p['operations'][0]['lineage'].pop('RAW')),B,K,allow,'abstained_conflict'),
 ('evidence_changed',changed(lambda p:p['evidence'].update(witness_id='other')),B,K,allow,'abstained_conflict'),
 ('no_verifier',P,B,K,None,'abstained_conflict'),
 ('truthy_not_boolean',P,B,K,lambda c,d:1,'abstained_conflict'),
 ('callback_mutation_isolated',P,B,K,mutate,'diagnostic_proposed')]
out=[]
for name,proposal,base,k,verify,expected in tests:
    before=copy.deepcopy((base,proposal))
    r=prepare_review(base,[proposal],**k,witness_verifier=verify); got=r['proposals'][0]
    assert got['status']==expected,(name,got)
    assert got['automatic_application'] is False and r['baseline']==base and (base,proposal)==before
    assert got['operations']==proposal['operations'] and got['evidence']==proposal['evidence']
    out.append(dict(id=name,status=got['status'],reason=got['abstention_reason'],unchanged=True,automatic_application=False))
result={'id':'CODEX-ATOMIC-BINDING-217','commit':'fd277576994a212f47f33a9acd083369a7db5d1a','code_sha256':src('codex/proposal_review.py'),'archive_sha256':src('exact.tgz'),'fixture202_sha256':src('docs/ATOMIC-RELATED-EDITS-QA-202.json'),'script_sha256':src(__file__),'ci_run':47518439964,'binding_digest':digest,'vectors202_passed':11,'native_proposal_tests_passed':7,'independent':out,'status':'PASS_TECHNICAL_ONLY','confidence':None,'selection':'BLOCKED_FOR_SELECTION'}
Path('evidence217.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
```

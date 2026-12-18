"""Verify native planner integration against the pinned source, never dispatch."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from contract import ContractError
from fm1_adapter import prepare, ALLOWED, MIDI

PIN = '54d9d57b041165db19ce379c94ce163bcba85187'
path = Path(sys.argv[1]).resolve()
data = path.read_bytes()
blob = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
if blob != PIN:
    raise SystemExit('Central contract pin mismatch')
spec = importlib.util.spec_from_file_location('fab_pinned_lab_contract', path)
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
on = dict(schema='FAB_TRACE_V2',run_id='synthetic-central-check',session_id='s',device_id='A',port=0,seq=1,direction='TX',mono_ns=2000000000,bytes_hex='903c64',source='SYNTHETIC',transport='fixture',clock_id='fixture')
off = dict(on,seq=2,mono_ns=2400000000,bytes_hex='803c00')
results = []
for name, profile in lab.PROFILES.items():
    native = profile['mode'] == 'FULL_SYSTEM'
    caps = sorted(ALLOWED.intersection(profile['capabilities'])) if native else [MIDI]
    try:
        result = prepare([on,off],profile=name,catalog=lab.PROFILES,planner=lab.plan,duration_ms=2800,origin_ns=0,capabilities=caps)
    except ContractError as exc:
        if native or str(exc) != 'native_only':
            raise
        results.append(dict(profile=name,result='EXPECTED_REJECTION',reason=str(exc)))
        continue
    if not native:
        raise SystemExit('Unexpected WASM acceptance')
    if result['plan']['status'] != 'PLANNED_NOT_EXECUTED' or any(v != 'NOT_EXECUTED' for v in result['plan']['capabilities'].values()):
        raise SystemExit('Unexpected execution status')
    if result['original_trace'] != [on,off]:
        raise SystemExit('Trace mismatch')
    results.append(dict(profile=name,result='PLAN_ACCEPTED',capabilities=caps,request_sha256=result['plan']['request_sha256'],execution='NOT_EXECUTED'))
print(json.dumps(dict(contract_blob=blob,results=results),indent=2,sort_keys=True))

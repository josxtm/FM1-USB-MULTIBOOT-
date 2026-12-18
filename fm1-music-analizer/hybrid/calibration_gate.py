"""Fail-closed integrity checks for a future externally reviewed calibration.

Passing this check is NOT scientific validation; no probabilities or proposals
are generated. Selection stays disabled until independent evidence is approved.
"""
import hashlib,json,re
from pathlib import Path
HEX=re.compile(r'^[0-9a-f]{64}$')

def check_provenance(manifest_path, expected_manifest_sha, wav_path, events):
    raw=Path(manifest_path).read_bytes()
    if not HEX.fullmatch(expected_manifest_sha) or hashlib.sha256(raw).hexdigest()!=expected_manifest_sha:
        raise ValueError('calibration manifest hash mismatch')
    h=hashlib.sha256()
    with open(wav_path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    wav_sha=h.hexdigest()
    doc=json.loads(raw)
    required=('method','calibration_bank_sha256','review_reference','families')
    if any(not doc.get(k) for k in required) or not HEX.fullmatch(doc['calibration_bank_sha256']):
        raise ValueError('missing calibration provenance')
    if doc.get('data_split')!='calibration' or doc['calibration_bank_sha256']==wav_sha:
        raise ValueError('calibration must be separate from evaluated WAV')
    families=doc['families']
    if not isinstance(families,dict) or not families: raise ValueError('model families required')
    for e in events:
        if not e.model_family or not e.model_id or not e.model_revision:
            raise ValueError('missing event model provenance')
        if families.get(e.model_family,{}).get(e.model_id)!=e.model_revision:
            raise ValueError('event model revision not covered')
        evidence=e.spectral_evidence
        if evidence is not None and evidence.get('wav_sha256')!=wav_sha:
            raise ValueError('spectral evidence refers to another WAV')
        if e.confidence is not None and e.calibration_id!=expected_manifest_sha:
            raise ValueError('confidence calibration does not match manifest')
    return {'status':'integrity_checked_only','wav_sha256':wav_sha,'manifest_sha256':expected_manifest_sha,'selection_allowed':False,'reason':'scientific validation and calibration transfer pending'}

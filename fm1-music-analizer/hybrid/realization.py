"""Verify an externally pinned render manifest; hashes do not authenticate origin."""
import hashlib,json,re,struct
from pathlib import Path
from pipeline import check_wav,digest

KINDS={'exact_pcm','new_render','counterfactual','modified','unknown'}

def pcm_sha256(path):
    check_wav(path)
    with open(path,'rb') as f:
        f.seek(12)
        while True:
            header=f.read(8)
            if len(header)!=8: raise ValueError('missing data chunk')
            name,n=struct.unpack('<4sI',header)
            if name==b'data':
                h=hashlib.sha256()
                while n:
                    block=f.read(min(n,1024*1024))
                    if not block: raise ValueError('truncated PCM')
                    h.update(block);n-=len(block)
                return h.hexdigest()
            f.seek(n+(n&1),1)

def load_pinned(path,expected):
    if not isinstance(expected,str) or not re.fullmatch(r'[0-9a-f]{64}',expected): raise ValueError('externally pinned manifest SHA-256 required')
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected: raise ValueError('manifest SHA-256 mismatch')
    obj=json.loads(raw)
    if not isinstance(obj,dict): raise ValueError('invalid manifest')
    return obj

def verify_realization(manifest_path,manifest_sha,project,refs,wav,*,baseline_path=None,baseline_sha=None):
    m=load_pinned(manifest_path,manifest_sha)
    required=('composition_id','revision','project_sha256','reference_sha256','wav_sha256','pcm_sha256','format','render','kind')
    if any(k not in m for k in required) or m['kind'] not in KINDS: raise ValueError('incomplete realization manifest')
    if any(not isinstance(m[k],str) or not m[k] for k in ('composition_id','revision')): raise ValueError('missing composition identity')
    render=m['render']
    if not isinstance(render,dict) or not isinstance(render.get('renderer'),str) or not render['renderer'] or not isinstance(render.get('dependencies'),list) or not isinstance(render.get('warnings'),list): raise ValueError('incomplete render provenance')
    if digest(project)!=m['project_sha256'] or digest(refs)!=m['reference_sha256'] or digest(wav)!=m['wav_sha256'] or pcm_sha256(wav)!=m['pcm_sha256']: raise ValueError('realization content hash mismatch')
    import soundfile as sf
    info=sf.info(str(wav));physical=check_wav(wav)
    fmt={**physical,'container':info.format,'subtype':info.subtype}
    if m['format']!=fmt: raise ValueError('realization WAV format mismatch')
    relation='unverified'
    if baseline_path is not None:
        base=load_pinned(baseline_path,baseline_sha)
        if any(k not in base for k in ('composition_id','revision','project_sha256','reference_sha256','pcm_sha256','format')): raise ValueError('incomplete baseline manifest')
        same_source=all(m[k]==base[k] for k in ('composition_id','revision','project_sha256','reference_sha256'))
        relation='exact_pcm' if same_source and m['pcm_sha256']==base['pcm_sha256'] and m['format']==base['format'] else 'different_or_unknown'
    elif baseline_sha is not None: raise ValueError('baseline path required')
    if m['kind']=='exact_pcm' and relation!='exact_pcm': raise ValueError('exact PCM requires independently pinned matching baseline')
    return {'declared_kind':m['kind'],'verified_pcm_relation':relation,'manifest_sha256':manifest_sha,'pcm_sha256':m['pcm_sha256'],'authentication':'not established by hashes'}

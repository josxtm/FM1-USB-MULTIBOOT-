"""Offline gate for DOTJOS metadata. Never fetch, boot or publish an original."""
import hashlib
import json
from pathlib import Path
import sys

def review(m, ident, path=None):
    if (m['schema'] != 'mwav-fm1.usb-storage.fw-intake/1'
        or m['mission'] != 'USB-STORAGE-DJOS-001'
        or m['reference_candidate'] != 'c837351546e76b5835bcfcb8ceb0fc1a0f459b49'):
        raise ValueError('wrong handoff')
    item, = [f for f in m['firmwares'] if f['id'] == ident]
    for key in ('version','author','source','license','package_format','host_msc_evidence'):
        if not item[key]:
            raise ValueError(key)
    if (m.get('execution_authorized_by_manifest') is not True
        or not m['central_contract'].get('host_msc_profile')
        or item.get('central_admission') != 'ADMITTED'):
        return 'BLOCKED_PROFILE_OR_AUTHORIZATION'
    if path is None:
        return 'MISSING_LOCAL_INPUT'
    if not path.is_file() or path.stat().st_size != item['size_bytes'] or not item['size_bytes']:
        raise ValueError('size')
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != item['sha256']:
            raise ValueError('sha256')
    return 'HASH_MATCH_REVIEW_REQUIRED'

if __name__ == '__main__':
    manifest = json.loads(Path(sys.argv[1]).read_text())
    for item in manifest['firmwares']:
        print(item['id'], item['version'], item['central_admission'], review(manifest,item['id']))

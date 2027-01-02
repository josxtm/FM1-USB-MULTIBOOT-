"""Independent TDL-009 caller for the unmodified GPL-3.0-only BRICK FM parser."""
from pathlib import Path
import io
import json
import sys
import importlib.util
from evidence import digest, require, Journal

HERE = Path(__file__).resolve().parent
CATALOG = json.loads((HERE/'releases.json').read_text())
module = Path('ref/brickfm/fm1proto.py')
require(digest(module.read_bytes()) == 'a15fc28db7c7ac30e07433c07ee4a264166f4e353c464a58f19043f644174fed', 'parser pin')
spec = importlib.util.spec_from_file_location('reference', module)
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)


def inspect(raw, meta, allow_trim=False):
    require(meta in CATALOG and len(raw) == meta['size'] and digest(raw) == meta['sha256'], 'pin')
    p = ref.Package(io.BytesIO(raw))
    require(p.product == meta['product'], 'identity')
    entries = p.inspect(verify=True, strict=not allow_trim)
    require(not any(e['encrypted'] for e in entries), 'unverified entry')
    require(len(entries) == 2 and {e['name'] for e in entries} == {'flash.bin','ota.bin'}, 'layout')
    missing = 0
    for e in entries:
        excess = e['offset'] + e['stored'] - p.image_len
        if excess > 0:
            require(allow_trim and e is p.loader and e['name'] == 'ota.bin'
                    and e['offset'] + e['size'] == p.image_len and excess < 32, 'padding')
            missing = excess
    return dict(product=p.product, sha256=digest(raw), flash_bytes=p.flash['size'],
                ota_bytes=p.loader['size'], trimmed=missing, strict_pass=not missing,
                physical_profile='UNKNOWN', write_authorized=False)


if __name__ == '__main__':
    journal = Journal(sys.argv[1])
    for meta in CATALOG:
        raw = (Path('corpus')/Path(meta['asset']).name).read_bytes()
        try:
            proof = inspect(raw, meta)
        except ref.FM1Error as exc:
            if str(exc) != 'invalid stored length':
                raise
            proof = inspect(raw, meta, allow_trim=True)
            require(proof['trimmed'] == 26, 'unexpected exception')
        print(meta['repo'], proof, journal.commit(proof['sha256'], proof))

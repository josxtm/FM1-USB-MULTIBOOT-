"""Recheck one captured run without invoking a guest. CWD = prepared fm1-emu."""
import gzip
import json
from pathlib import Path
import sys
from verify import decode, oracle, sha

if not __debug__:
    raise RuntimeError('checks require assertions')

root = Path(sys.argv[1])
rows = json.loads((root/'results.json').read_text())
assert len(rows) == 41
ref = oracle()
assert [r['case'] for r in rows] == (
    'limits wall init ro invalid outside short before-csw post-unplug post-reset '
    'post-abort reconnect wrong-binding wrong-epoch wrong-plan wrong-view '
    'pre-save empty before empty after recover '.split()
    + 'init commit recover'.split()*4
    + 'cancel-second second both enospc recover recover cpu'.split())
for i,r in enumerate(rows):
    assert r['file'] == f"{i:02}-{r['profile']}-{r['case']}.log"
    raw = (root/r['file']).read_bytes()
    assert sha(raw) == r['sha256'] and r['base_pin'] and r['tree_empty']
    assert r['status'] == {1:'wall',16:70,18:71,20:72,38:1,39:1,40:137}.get(i,0)
    if i in range(3,18) or i in (34,37,38,39):
        assert r['before'] == r['after']
    if i in range(2,38):
        assert b'CPU ' in raw and b'END mode=' in raw
        decode(raw, ('OLD-poll','OLD-irq','NEW-poll','NEW-irq').index(r['profile']), ref)
    if i in range(8,14) or i == 34:
        assert b'guest_csw_tag=73' in raw and b'accepted=false' in raw
        assert b'DENIED' in raw and b'DURABLE' not in raw
    if i == 37:
        assert b'RUST persist offset 4096 len 4961 errno 28' in raw
        assert b'RETRY generation=2, receipts=2' in raw
assert rows[19]['after'] == rows[2]['after']
assert len({rows[i]['after'] for i in (20,21,23,24,26,27,29,30,32,33,34)}) == 1
assert rows[35]['after'] == rows[36]['after']
for part in ('OLD','NEW'):
    for mode in ('poll','irq'):
        name = f'{part}-{mode}.trace.gz'
        assert gzip.decompress((root/name).read_bytes()) == gzip.decompress(
            Path('ref/f03-r9/logs',name).read_bytes())
print('PASS 41 captured outcomes, independent guest DMA comparison, 4 RO traces')

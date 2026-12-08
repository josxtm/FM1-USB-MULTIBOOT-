#!/usr/bin/env python3
"""Read-only registry audit. No firmware downloads or branch mutations."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

root = Path(__file__).resolve().parents[1]
data = json.loads((root / 'PROJECTS.json').read_text(encoding='utf-8'))
projects = data['projects']
ids = [p['id'] for p in projects]
if len(ids) != len(set(ids)):
    raise SystemExit('Duplicate project ids')
known = set(data['observed_branches'])
if any(p['branch'] and p['branch'] not in known for p in projects):
    raise SystemExit('Project branch absent from reviewed snapshot')

# FM1 UNIVERSE: read-only descriptive graph consistency (not authorization).
universe = json.loads((root / 'FM1-UNIVERSE.json').read_text(encoding='utf-8'))
manual = (root / 'FM1-UNIVERSE.md').read_text(encoding='utf-8')
def require(condition, message):
    if not condition:
        raise SystemExit('FM1 UNIVERSE: ' + message)

def md(value):
    return ('—' if value is None else str(value)).replace('|', '\\|').replace('\\n', ' ')

def row(values):
    return '| ' + ' | '.join(md(value) for value in values) + ' |'

require(universe['schema'] == 1 and universe['authority'] == 'descriptive_only', 'schema or authority')
require(universe['repository'] == data['repository'], 'repository')
require(universe['revision'] == data['universe']['revision'], 'revision mismatch')
nodes = universe['nodes']
edges = universe['edges']
node_ids = {node['id'] for node in nodes}
edge_ids = {edge['id'] for edge in edges}
require(len(node_ids) == len(nodes), 'duplicate nodes')
require(len(edge_ids) == len(edges), 'duplicate edges')
require(all(node['parent'] is None or node['parent'] in node_ids for node in nodes), 'unknown parent')
require({node['project_id'] for node in nodes if node['project_id']} == set(ids), 'project discovery coverage')
require(all(edge['source'] in node_ids and edge['target'] in node_ids and edge['id'] == ':'.join((edge['source'], edge['target'], edge['kind'])) for edge in edges), 'unknown endpoints or edge ID')
legacy = universe['legacy_protocol_topology']
require({edge['id'] for edge in edges if edge['kind'] == 'order'} == set(legacy['order_edges']), 'order routes drift')
require(len(legacy['order_edges']) == 4 and all(edge['scope'] == 'legacy_protocol' for edge in edges if edge['kind'] == 'order'), 'new descriptive order route')
require(all(edge['transport_verified'] is False for edge in edges), 'descriptive graph cannot certify transport')
require(all(row([n['id'], n['name'], n['kind'], n['scope'], '[canónica](' + n['source'] + ')']) in manual for n in nodes), 'Markdown node table drift')
require(all(row([e['source'], e['target'], e['kind'], e['status'], e['scope']]) in manual for e in edges), 'Markdown edge table drift')
protocols = universe['protocols']
require(len({p['id'] for p in protocols}) == len(protocols), 'duplicate protocol')
require(all(row([p['name'], p['version'], p['status'], p['scope'], '[documento](' + p['source'] + ')']) in manual for p in protocols), 'Markdown protocol table drift')
require(str(len(nodes)) + ' elementos de representación' in manual and str(len(edges)) + ' relaciones descriptivas' in manual, 'Markdown counts drift')
print(f'FM1 UNIVERSE: {len(nodes)} elements, {len(edges)} relations, {len(protocols)} protocols/mechanisms; descriptive checks PASS')

repo = os.environ.get('GITHUB_REPOSITORY', data['repository'])
if repo != data['repository']:
    raise SystemExit('Repository mismatch')
headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'FM1-registry-audit'}
if os.environ.get('GH_TOKEN'):
    headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
# Compare protocol IDs with the immutable Git blob, not mutable visual state.
import base64
import hashlib
blob_url = f"https://api.github.com/repos/{repo}/git/blobs/{legacy['blob_sha']}"
with urlopen(Request(blob_url, headers=headers), timeout=30) as response:
    blob = json.load(response)
raw = base64.b64decode(blob['content'])
require(hashlib.sha1(b'blob ' + str(len(raw)).encode() + bytes([0]) + raw).hexdigest() == legacy['blob_sha'], 'legacy blob SHA mismatch')
old = json.loads(raw)
require(len(old['nodes']) == legacy['node_count'] and len(old['edges']) == legacy['edge_count'], 'legacy counts drift')
require({n['id']: n['parent'] for n in old['nodes']} == {n['id']: n['parent'] for n in nodes if n['id'] in {o['id'] for o in old['nodes']}}, 'legacy node identities/parents drift')
require({tuple(e[k] for k in ('id', 'source', 'target', 'kind', 'status')) for e in old['edges']} == {tuple(e[k] for k in ('id', 'source', 'target', 'kind', 'status')) for e in edges if e['scope'] == 'legacy_protocol'}, 'legacy edges drift')
print('FM1 UNIVERSE: immutable protocol topology PASS')

branches = set()
page = 1
while True:
    url = f'https://api.github.com/repos/{repo}/branches?per_page=100&page={page}'
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        items = json.load(response)
    if not isinstance(items, list):
        raise SystemExit('Unexpected branch response')
    branches.update(item['name'] for item in items)
    if len(items) < 100:
        break
    page += 1
missing = sorted({p['branch'] for p in projects if p['branch']} - branches)
report = {'repository': repo, 'branch_count': len(branches), 'branches': sorted(branches), 'new_since_review': sorted(branches-known), 'removed_since_review': sorted(known-branches), 'missing_project_branches': missing, 'research_without_branch': [p['id'] for p in projects if not p['branch']]}

# Check live local documentation pointers, not renderer behavior or permissions.
# Research without a located branch and the explicit Manager exception are not failures.
from urllib.parse import quote, urlencode
from urllib.error import HTTPError, URLError
consumer_refs = {}
skipped_consumers = {}
cache = {}
for project in projects:
    pid = project['id']
    if pid == 'manager':
        skipped_consumers[pid] = 'excluded_by_owner'
        continue
    if not project['branch']:
        skipped_consumers[pid] = 'research_without_branch'
        continue
    if pid in {'wifi', 'cho', 'knowledge', 'knowledge-radar', 'emulator-qa'}:
        ref, path = 'docs/fm1-practice', 'fm1-practice/knowledge-base/AGENTS.md'
    else:
        ref, path = project['branch'], project['entry']
    key = (ref, path)
    if key not in cache:
        locator = f'https://api.github.com/repos/{repo}/contents/{quote(path, safe="/")}?' + urlencode({'ref': ref})
        try:
            with urlopen(Request(locator, headers=headers), timeout=15) as response:
                item = json.load(response)
            content = base64.b64decode(item['content']).decode('utf-8')
            pointer = f'https://github.com/{repo}/blob/main/FM1-UNIVERSE.json'
            cache[key] = {'status': 'reference_present' if pointer in content else 'reference_missing',
                          'ref': ref, 'path': path, 'blob_sha': item['sha']}
        except (HTTPError, URLError, TimeoutError, ValueError, KeyError) as exc:
            cache[key] = {'status': 'unavailable', 'ref': ref, 'path': path,
                          'reason': str(exc)}
    consumer_refs[pid] = cache[key]
# A present documentation link is not evidence that a running agent or private app uses it.
report['consumer_documentation'] = consumer_refs
report['consumer_excluded_or_unlocated'] = skipped_consumers
report['consumer_reference_missing'] = sorted(k for k, v in consumer_refs.items() if v['status'] == 'reference_missing')
report['consumer_reference_unavailable'] = sorted(k for k, v in consumer_refs.items() if v['status'] == 'unavailable')
report['consumer_reference_present'] = sorted(k for k, v in consumer_refs.items() if v['status'] == 'reference_present')
report['consumer_scope'] = 'Documentation only; no runtime adoption, private renderer or authorization certification.'

out = root / 'registry-audit'
out.mkdir(exist_ok=True)
(out / 'branches.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
lines = ['# FM1 — Auditoría del inventario', '', f'Ramas actuales: {len(branches)}', '']
for label, key in [('Ramas nuevas', 'new_since_review'), ('Ramas retiradas', 'removed_since_review'), ('Ramas de proyecto ausentes', 'missing_project_branches'), ('Investigaciones sin rama', 'research_without_branch')]:
    lines.extend(['## '+label, *(['- '+s for s in report[key]] or ['- Ninguna']), ''])
lines.extend(['## Referencias locales FM1 UNIVERSE', '', 'Comprobación documental; no certifica aplicación en ejecución.', ''])
for label, key in [('Referencia presente', 'consumer_reference_present'), ('Referencia ausente', 'consumer_reference_missing'), ('Fuente no disponible', 'consumer_reference_unavailable')]:
    lines.extend(['### '+label, *(['- '+s for s in report[key]] or ['- Ninguna']), ''])
lines.extend(['### Excluidos / sin rama', *(['- '+k+': '+v for k, v in sorted(skipped_consumers.items())] or ['- Ninguno']), ''])
lines.extend(['## Ramas actuales', *['- '+s for s in report['branches']], ''])
summary = '\n'.join(lines)
(out / 'report.md').write_text(summary, encoding='utf-8')
if os.environ.get('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
        f.write(summary+'\n')
print(summary)
if missing:
    raise SystemExit('Referenced project branch missing')

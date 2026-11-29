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
repo = os.environ.get('GITHUB_REPOSITORY', data['repository'])
if repo != data['repository']:
    raise SystemExit('Repository mismatch')
headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'FM1-registry-audit'}
if os.environ.get('GH_TOKEN'):
    headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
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
out = root / 'registry-audit'
out.mkdir(exist_ok=True)
(out / 'branches.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
lines = ['# FM1 — Auditoría del inventario', '', f'Ramas actuales: {len(branches)}', '']
for label, key in [('Ramas nuevas', 'new_since_review'), ('Ramas retiradas', 'removed_since_review'), ('Ramas de proyecto ausentes', 'missing_project_branches'), ('Investigaciones sin rama', 'research_without_branch')]:
    lines.extend(['## '+label, *(['- '+s for s in report[key]] or ['- Ninguna']), ''])
lines.extend(['## Ramas actuales', *['- '+s for s in report['branches']], ''])
summary = '\n'.join(lines)
(out / 'report.md').write_text(summary, encoding='utf-8')
if os.environ.get('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
        f.write(summary+'\n')
print(summary)
if missing:
    raise SystemExit('Referenced project branch missing')

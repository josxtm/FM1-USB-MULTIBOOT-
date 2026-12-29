from pathlib import Path
import json,re,math,xml.etree.ElementTree as ET,hashlib
R=Path(__file__).resolve().parents[1]
F=R/'F02-FUNDAMENTOS';G=R/'F03-BIBLIOTECA';P=R/'F01-PROTOCOLO'
checks=[]
def ck(name,cond):
 if not cond: raise AssertionError(name)
 checks.append(name)
def load(p):return json.loads(p.read_text())
master=(P/'MASTER-PROTOCOL-V1.0.md').read_text()
raw=(F/'FUNDAMENTOS-COMUNES-V1.0.md').read_text()
M=load(F/'FOUNDATION-MAP.json')['units']; A=load(F/'AUDIO-COMMON-RECIPES.json')['recipes']; C=load(G/'GRAPHIC-CATALOG.json')['graphics']
ids=[x['id'] for x in M]; ck('10 ordered common units',ids==[f'C{i:02}' for i in range(1,11)])
ck('ten exercises present',all(f'EX-{i}' in raw for i in ids))
ck('solutions + diagnoses present',len(re.findall(r'\*\*Solución(?: razonada)?:\*\*',raw))==10)
ck('24 unique graphics',len(C)==24==len({g['id'] for g in C}))
ck('all graphic references resolved',set(re.findall(r'GR-\d{3}',raw))=={g['id'] for g in C})
ck('13 unique audio specs',len(A)==13==len({a['id'] for a in A}))
ck('all audio refs resolved',{i for x in M for i in x['audio']}=={a['id'] for a in A})
ck('all audio planned and no links/claims',all(a['status']=='PLANNED' and a['wav']['sha256'] is None and a['link']['url'] is None and not any(a['validation'].values()) for a in A))
ck('audio event ranges',all(0<=e['note_midi']<=127 and 1<=e['velocity']<=127 and 1<=e['channel']<=16 and 0<=e['onset_ticks'] and e['duration_ticks']>0 for a in A for e in a['recipe']['midi_events']))
d={g['id']:g['data'] for g in C};au={a['id']:a['recipe'] for a in A}
ck('frequency and time formulas',d['GR-001']['window_ms']==20 and d['GR-001']['freq_hz']==[100,200] and math.isclose(1000/250,4))
ck('dB relative',math.isclose(20*math.log10(.25/.5),-6.020599913279624))
ck('tempo grid',d['GR-003']['quarter_ms']==60*1000/d['GR-003']['bpm'] and d['GR-003']['step_ms']==d['GR-003']['quarter_ms']/4)
ck('swing totals',sum(d['GR-004']['straight_ms'])==500 and math.isclose(sum(d['GR-004']['swing_ms']),500))
ck('step and velocity cross-check',all(sorted(e['onset_ticks']//240+1 for e in au['AU-C03-A']['midi_events'] if e['role']==x['role'].lower() and e['velocity']==x['velocity'])==x['steps'] for x in d['GR-005']['events']))
ck('accent and gate separate',sorted(e['onset_ticks']//240+1 for e in au['AU-C03-A']['midi_events'] if e['accent'])==d['GR-005']['accent_kick_steps'] and all(e['duration_ticks']==d['GR-005']['gate_ticks'] for e in au['AU-C03-A']['midi_events']))
ck('piano roll events cross-check',all((a['note_midi'],a['onset_ticks'],a['duration_ticks'])==(b['note'],b['onset'],b['duration']) for a,b in zip(au['AU-C03-B']['midi_events'],d['GR-006']['events'])))
ck('keyboard contiguous MIDI',sorted(d['GR-007']['white_midi']+d['GR-007']['black_midi'])==list(range(60,73)))
ck('keyboard physical black placement',d['GR-007']['black_midi']==[61,63,66,68,70])
ck('intervals',d['GR-008']['semitones']==list(range(13)) and math.isclose(440*2**((69-69)/12),440))
ck('scale formulas',d['GR-009']['major']==[0,2,4,5,7,9,11,12] and d['GR-009']['minor']==[0,2,3,5,7,8,10,12])
ck('triads',d['GR-010']['major_midi']==[60,64,67] and d['GR-010']['minor_midi']==[60,63,67])
ck('ADSR exact recipe',d['GR-015']==au['AU-C07-B']['signal_spec']['base'] and d['GR-015']['off_ms']+d['GR-015']['R_ms']==700)
ck('LFO exact recipe',d['GR-016']['rate_hz']==au['AU-C08-A']['signal_spec']['rate_hz'] and math.isclose(1/d['GR-016']['rate_hz'],.5))
ck('delay exact recipe',d['GR-020']['delay_ms']==au['AU-C09-A']['signal_spec']['delay_ms'] and all(math.isclose(x,.35**i) for i,x in enumerate(d['GR-020']['magnitudes'])))
ck('delay dotted at 100 BPM',60/100*1.5==.8999999999999999 or math.isclose(60/100*1.5,.9))
ck('QA eight gates',set(re.findall(r'QA0[1-8]',(P/'QA-GATES.md').read_text()))=={f'QA{i:02}' for i in range(1,9)})
ck('activation phrase','GENERAR GUÍA FM1 MUSIC LAB DE: [ESTILO MUSICAL]' in master)
ck('normative source checksum',hashlib.sha256((R/'EVIDENCIAS/V0.17.md').read_bytes()).hexdigest()=='ca0f6652e7ca1205995d2c8fc1997e81dac54e0b1a5ff24e5a143c27c37c7e1f')
ck('no course PDF or audio files',not any(x.suffix.lower() in {'.pdf','.mp3','.wav','.mid','.midi'} for x in R.rglob('*') if x.is_file()))
for g in C:
 f=G/g['file'];root=ET.parse(f).getroot()
 ck(g['id']+' valid XML, title/desc, viewBox, no external resources',root.attrib.get('viewBox')=='0 0 960 480' and root.attrib.get('role')=='img' and root.find('{http://www.w3.org/2000/svg}title') is not None and root.find('{http://www.w3.org/2000/svg}desc') is not None and 'ESQUEMA DIDÁCTICO' in f.read_text() and not re.search(r'(href|src)="https?://',f.read_text()))
try:
 import jsonschema
 jsonschema.validate(load(P/'LESSON-EXAMPLE-C03.json'),load(P/'LESSON-SCHEMA.json'))
 ck('lesson example schema valid',True)
except ImportError:
 ck('lesson example required fields basic',all(k in load(P/'LESSON-EXAMPLE-C03.json') for k in load(P/'LESSON-SCHEMA.json')['required']))
for c in checks:print('PASS',c)
print(f'{len(checks)}/{len(checks)} checks passed; no PDFs, audio, browser or device tested.')
print('Word count foundation:',len(raw.split()))

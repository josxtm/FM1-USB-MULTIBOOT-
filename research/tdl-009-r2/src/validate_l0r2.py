"""Validate complete recorded execution, not a simulator. Exclude historical trace from R2 pass."""
import argparse,re,json,collections
from pathlib import Path
CASE=re.compile(r'^R2_CASE (\d+) (.+?) pc=(0x[0-9a-f]+) requested=(\d+) engine=(\d+) interp=(\d+) engine_due=(true|false) interp_due=(true|false) result=ALIGNED$')
RESULT=re.compile(r'^R2_RESULT (\d+) (.+) (MATCH|DIFF)$')
def validate(text, exit_code, expected=1358):
    errors=[];cases={};results={};over=0; hist=collections.Counter();unaligned=0
    for line in text.splitlines():
        if line.startswith('R2_CASE '):
            m=CASE.fullmatch(line)
            if not m: unaligned+=1;errors.append('invalid/unaligned case: '+line[:200]);continue
            j,label,pc,requested,engine,interp,ed,idue=m.groups();j=int(j);requested,engine,interp=map(int,(requested,engine,interp))
            if j in cases:errors.append(f'duplicate case {j}')
            cases[j]=label;hist[label]+=1;over+=engine>requested
            if not 1<=requested<=64 or not 1<=engine<=64 or engine!=interp:errors.append(f'count mismatch {j}')
        elif line.startswith('R2_RESULT '):
            m=RESULT.fullmatch(line)
            if not m: errors.append('invalid result');continue
            j,label,status=m.groups();j=int(j)
            if j in results:errors.append(f'duplicate result {j}')
            results[j]=(label,status)
            if status!='MATCH':errors.append(f'diff {j}')
    required=set(range(1,expected+1))
    if set(cases)!=required or set(results)!=required:errors.append('incomplete/extra case identifiers')
    if any(results.get(j,(None,None))[0]!=label for j,label in cases.items()):errors.append('case/result labels differ')
    if expected==1358:
        if hist['DecBr']!=102 or sum(v for k,v in hist.items() if k.startswith('seq '))!=120:errors.append('unexpected DecBr or sequence coverage')
        if '690 encodings placed, by kind:' not in text or '33807 distinct encodings from 2 packages' not in text:errors.append('corpus inventory mismatch')
    if not re.search(rf'^L0: {expected} runs, 0 differing;',text,re.M): errors.append('missing clean harness summary')
    if exit_code!=0:errors.append(f'exit status {exit_code}')
    return {'expected':expected,'aligned':len(cases),'unaligned':unaligned,'matched':sum(v[1]=='MATCH' for v in results.values()),'overshot_requested':over,'decbr':hist['DecBr'],'errors':errors,'verdict':'PASS' if not errors else 'FAIL_OR_INCOMPLETE'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('log');p.add_argument('--exit-code',type=int,required=True);a=p.parse_args();r=validate(Path(a.log).read_text(),a.exit_code);print(json.dumps(r,indent=2));raise SystemExit(r['verdict']!='PASS')

"""Conservative per-case acceptance: no silent aggregation or missing evidence."""

def check_regression(baseline, candidate):
    """Both dicts map case IDs to TP/FP/FN. Failure is closed on missing cases."""
    if not baseline or set(baseline) != set(candidate):
        return {'pass':False,'reason':'missing or mismatched cases'}
    regressions=[]
    for key in sorted(baseline):
        before, after = baseline[key], candidate[key]
        if any(not isinstance(row,dict) or any(type(row.get(k)) is not int or row[k]<0 for k in ('tp','fp','fn')) for row in (before,after)):
            return {'pass':False,'reason':f'invalid counts: {key}'}
        if before['tp']+before['fn'] != after['tp']+after['fn']:
            return {'pass':False,'reason':f'reference denominator changed: {key}'}
        if after['tp'] < before['tp'] or after['fp'] > before['fp'] or after['fn'] > before['fn']:
            regressions.append(key)
    return {'pass':not regressions,'regressions':regressions}

def check_note_identities(baseline, candidate):
    """Set of previously correct reference IDs must remain matched, per case."""
    if not baseline or set(baseline)!=set(candidate):
        return {'pass':False,'reason':'missing or mismatched cases'}
    missing={}
    for case in baseline:
        old=baseline[case]; new=candidate[case]
        if not isinstance(old,list) or not isinstance(new,list) or not all(isinstance(x,str) and x for x in old+new) or len(set(old))!=len(old) or len(set(new))!=len(new):
            return {'pass':False,'reason':f'invalid reference identities: {case}'}
        lost=sorted(set(old)-set(new))
        if lost: missing[case]=lost
    return {'pass':not missing,'lost':missing}

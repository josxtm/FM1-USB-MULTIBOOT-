"""Validate paired drag evidence, without extrapolating emulator timings to FPS."""
from math import isfinite
from statistics import median


def same_rect(a, b, tol=3):
    return len(a) == len(b) == 4 and all(abs(x-y) <= tol for x,y in zip(a,b))


def valid_rect(a):
    return len(a) == 4 and all(type(x) is int for x in a) and a[0] < a[2] and a[1] < a[3]


def compare_pair(closed, opened, *, tolerance=3, min_samples=10):
    if type(tolerance) is not int or tolerance < 0 or type(min_samples) is not int or min_samples < 1:
        raise ValueError('Invalid comparison policy')
    if closed.get('feedback') != 'closed' or opened.get('feedback') != 'open':
        raise ValueError('Expected closed and open trials')
    for key in ('source_commit', 'run_id', 'build', 'viewport', 'node', 'delta', 'duration_ms'):
        if key not in closed or key not in opened or closed[key] != opened[key] or not closed[key]:
            raise ValueError(f'Noncomparable {key}')
    node = closed['node']
    dx,dy = closed['delta']
    if not valid_rect(closed['viewport']) or any(type(x) is not int for x in (dx,dy)) or (dx == dy == 0) or (dx and dy):
        raise ValueError('Invalid viewport or gesture')
    if type(closed['duration_ms']) is not int or closed['duration_ms'] <= 0:
        raise ValueError('Invalid gesture duration')
    for trial in (closed,opened):
        if trial.get('path_verified') is not True:
            raise ValueError('Unverified gesture path')
        before,after = trial['before'],trial['after']
        if not before or before.keys() != after.keys() or node not in before:
            raise ValueError('Topology changed or target absent')
        if any(not valid_rect(r) for r in (*before.values(),*after.values())):
            raise ValueError('Malformed observed bounds')
        if any(not same_rect(before[k],after[k],tolerance) for k in before if k != node):
            raise ValueError('Other node moved')
        a,b = before[node],after[node]
        mx,my = (b[0]+b[2]-a[0]-a[2])/2,(b[1]+b[3]-a[1]-a[3])/2
        if same_rect(a,b,tolerance) or mx*dx+my*dy <= 0:
            raise ValueError('Target did not move in intended direction')
        stats=trial['stats']
        n=stats['samples']; over=stats['over_60hz_budget']
        if type(n) is not int or n < min_samples or type(over) is not int or not 0 <= over <= n:
            raise ValueError('Insufficient or invalid frame samples')
        vals=[stats[k] for k in ('p50_ms','p95_ms','p99_ms')]
        if any(type(x) not in (int,float) or not isfinite(x) or x <= 0 for x in vals) or vals != sorted(vals):
            raise ValueError('Invalid frame timing')
    for key in ('before','after'):
        a,b=closed[key],opened[key]
        if a.keys()!=b.keys() or any(not same_rect(a[k],b[k],tolerance) for k in a):
            raise ValueError(f'Noncomparable {key} layout')
    a,b=closed['stats'],opened['stats']
    return {'status':'comparable', 'closed_samples':a['samples'], 'open_samples':b['samples'],
            'delta_p50_ms':round(b['p50_ms']-a['p50_ms'],3),
            'delta_p95_ms':round(b['p95_ms']-a['p95_ms'],3),
            'delta_p99_ms':round(b['p99_ms']-a['p99_ms'],3),
            'delta_over_budget_pp':round(100*(b['over_60hz_budget']/b['samples']-a['over_60hz_budget']/a['samples']),3),
            'physical_fps':'not_measured'}


def compare_counterbalanced(trials, *, tolerance=3, min_samples=10):
    """Two paired deltas in ABBA order, with a common layout and provenance.
    Report descriptive variation, not significance or physical frame rate.
    """
    if len(trials) != 4 or [t.get('feedback') for t in trials] != ['closed','open','open','closed']:
        raise ValueError('Expected four complete trials in ABBA order')
    a,b,c,d=trials
    kwargs={'tolerance':tolerance,'min_samples':min_samples}
    forward=compare_pair(a,b,**kwargs)
    reverse=compare_pair(d,c,**kwargs)
    # Check all runs against the same reference rather than allowing pairwise drift.
    for trial in trials[1:]:
        for key in ('source_commit','run_id','build','viewport','node','delta','duration_ms'):
            if trial[key] != a[key]:
                raise ValueError(f'Counterbalanced trials differ in {key}')
        for key in ('before','after'):
            if trial[key].keys() != a[key].keys() or any(
                    not same_rect(a[key][k],trial[key][k],tolerance) for k in a[key]):
                raise ValueError(f'Counterbalanced trials differ in {key} layout')
    metrics={}
    for key in ('delta_p50_ms','delta_p95_ms','delta_p99_ms','delta_over_budget_pp'):
        values=[forward[key],reverse[key]]
        metrics[key]={'median':round(median(values),3),'min':min(values),'max':max(values)}
    return {'status':'comparable','order':['closed','open','open','closed'],
            'pairs':[{'order':'AB',**forward},{'order':'BA',**reverse}],
            'metrics':metrics,'total_samples':sum(t['stats']['samples'] for t in trials),
            'physical_fps':'not_measured','causal_effect':'not_established'}

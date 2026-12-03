"""Experimental processing plans, not a claim of accuracy or speed."""
def profile(name, *, baseline='basic-pitch'):
    if name == 'FAST':
        return {'engines':['basic-pitch'],'baseline':'basic-pitch','policy':'original unchanged'}
    if name == 'BALANCED':
        if baseline not in ('basic-pitch','dettato'): raise ValueError('unsupported baseline')
        return {'engines':[baseline],'baseline':baseline,'policy':'explicit selection; automatic routing BLOCKED pending independent validation'}
    if name == 'MAX PRECISION':
        if baseline not in ('basic-pitch','dettato'): raise ValueError('unsupported baseline')
        return {'engines':['basic-pitch','dettato'],'baseline':baseline,'policy':'run both; keep baseline; consensus proposals unpromoted'}
    raise ValueError('unknown profile')

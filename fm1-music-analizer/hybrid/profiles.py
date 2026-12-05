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

def execution_mode(name, *, engine=None):
    """Describe explicit operational scope; this does not launch or select a model."""
    if name == 'PRIVATE ORIGINAL':
        if engine is not None: raise ValueError('private engine is an external contract')
        return {'status':'BLOCKED','scope':'private v2.77 external engine; not supplied or modified','automatic_selection':False,'automatic_correction':False}
    if name == 'HYBRID OPERATIONAL':
        if engine not in ('basic-pitch','dettato'): raise ValueError('explicit available engine required')
        return {'status':'manual','engines':[engine],'scope':'WAV validation, stock inference, quarantine, provenance and exports','automatic_selection':False,'automatic_correction':False}
    if name == 'EXPERIMENTAL LAB':
        if engine is not None: raise ValueError('experimental tools do not select an engine')
        return {'status':'diagnostic_only','scope':'observer, activations, PHASE, identity and atomic proposals','baseline_mutation':False,'automatic_selection':False,'automatic_correction':False}
    raise ValueError('unknown execution mode')

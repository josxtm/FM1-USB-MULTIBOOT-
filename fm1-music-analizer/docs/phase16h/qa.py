from evaluate import graph,rowsets,compare
from transkun_run import valid_note
r=[[40,1,1.3],[40,1.08,1.38]]
a,p=rowsets(graph(r,[[40,1.04,1.34]],False))
assert not a and p=={0,1}
assert rowsets(graph(r,[[40,1.04,1.34],[40,1.04,1.34]],False))==({0,1},{0,1})
v=compare(r,{'Basic Pitch':[], 'Dettato GROUPED':[[40,1.,1.3]],'Dettato RAW':[[40,1.08,1.38]],'Transkun':[[40,1.08,1.5]]},3.,False)
assert v['attack']['transkun_exclusive_confirmed']==1 and v['attack']['grouped_always_lost_if_replaced']==1
assert v['attack']['transkun_exclusive_also_in_raw_possible']==1 and v['complete']['transkun_exclusive_confirmed']==0
assert valid_note(60,0,1,1) and not valid_note(-64,0,1,1) and not valid_note(128,0,1,1)
assert not valid_note(60,1,0,1) and not valid_note(60,-.01,1,1) and not valid_note(60,0,1.01,1)
assert not valid_note(60,0,float('inf'),1) and not valid_note(60,float('nan'),1,1)
print('12 verificaciones PASS')

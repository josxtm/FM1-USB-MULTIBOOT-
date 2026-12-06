import numpy as np
from prototype import propose
t=np.arange(0,3,.01); n=np.ones((len(t),88))*.40; z=np.zeros_like(n)
x=(40,1.0,1.24); y=(40,1.02,1.23)
def f(b,l,r,score=n):return propose(b,l,r,score,score,t,3,28,84)
assert len(f([], [x],[y])[0])==1
assert f([x],[x],[y])[1]['baseline_conflict']==1
assert f([], [x,x],[y])[1]['no_unique_pair']==2
assert f([], [x],[y,y])[1]['no_unique_pair']==1
assert not f([], [x],[y],z)[0]
assert not f([], [(40,.1,.25)],[(40,.11,.26)])[0]
q=(40,1.08,1.3); r=(40,1.09,1.31)
assert f([], [x,q],[y,r])[1]['proposal_conflict']==2
assert not f([], [x],[])[0]
print('8 contrivances PASS')

import numpy as np
from prototype import X,wave_model,locate,apply,propose
g=lambda z:np.tile(10**(z/20),(6,1))
broken=np.where(X<0,-20-10*X,-16+12*X)
smooth=-20+6*X**2+X**3
assert wave_model(g(broken))==6
assert wave_model(g(smooth))==0
S=[[48,1.,1.60]]; R=[[48,1.005,1.21],[48,1.22,1.53]]
c,a=locate(R,S,3.); assert len(c)==1 and c[0][1][1]==1.
assert apply(S,[(*c[0],6)])==[[48,1.,1.21],[48,1.22,1.53]]
assert not locate(R,[*S,[48,1.18,1.28]],3.)[0]
assert not locate(R[1:],S,3.)[0]
x=np.zeros(3*44100,dtype=np.float32)
assert not propose(x,44100,R,S)[0]
assert apply(S,[])==S
try: apply(S,[(0,(48,.99,1.2),(48,1.22,1.53),6)])
except ValueError: pass
else: raise AssertionError('attack moved')
print('9 QA cases PASS')

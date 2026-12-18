from refcore import *
import numpy as np
data=load('heldout'); N=16000000
d=[]
for w in W:
    for t in TAPES['heldout']:
        row=data[w,t][N]; a=group_value(row,'GROWN_HASH',64); b=group_value(row,'SEED_SET',64)
        if a is not None and b is not None: d.append(a-b)
s=order_ci(d,1-.05/3); print('pooled over weights (descriptive) n',s['n'],'median %.3f [%.3f, %.3f]'%(s['median'],s['lo'],s['hi']),'positive',sum(x>0 for x in d))

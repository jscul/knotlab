from refcore import *
import numpy as np
data=load('heldout'); N=16000000
ms=[];ps=[]
for r in (16,32,64,128,256,512,1024):
    v=[];A=0;Bs=0
    for t in TAPES['heldout']:
        c=data[3748,t][N]['seed_set']; a=alpha_full(c,r,N,3)
        if a is None: continue
        v.append(a); A+=c['counts'][str(r)]-3; Bs+=c['counts'][str(2*r)]-3
    ms.append(round(float(np.mean(v)),2)); ps.append(round(float(np.log2(Bs/A)),2))
print('seed means',ms,'pooled',ps)

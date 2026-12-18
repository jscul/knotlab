from refcore import *
import numpy as np
data=load('heldout')
CELLS=[(1000000,16),(1000000,32),(4000000,16),(4000000,32),(4000000,64),(16000000,32),(16000000,64)]
for g in ('SEED_SET','GROWN_HASH'):
    out=[]
    for n,r in CELLS:
        v=[group_value(data[3748,t][n],g,r) for t in TAPES['heldout']]; v=[x for x in v if x is not None]
        s=order_ci(v,.95)
        out.append(f"{n//10**6}M r{r}: in-band {sum(5/3<=x<=2.4 for x in v)}/{len(v)} med {s['median']:.2f} 95%[{s['lo']:.2f},{s['hi']:.2f}]")
    print(g,'; '.join(out))
# do grown names repeat across checkpoints?
same14=sum(data[3748,t][1000000]['grown_names']==data[3748,t][4000000]['grown_names'] for t in TAPES['heldout'])
ov416=sum(len(set(data[3748,t][4000000]['grown_names'])&set(data[3748,t][16000000]['grown_names'])) for t in TAPES['heldout'])
print('histories with identical grown pair at 1M and 4M:',same14,'/48; shared grown names 4M vs 16M:',ov416,'of 96')

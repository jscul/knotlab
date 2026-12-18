import sys
from refcore import *
from statistics import mean
data = load('heldout')
CELLS = [(1000000,16),(1000000,32),(4000000,16),(4000000,32),(4000000,64),(16000000,32),(16000000,64)]
EXTRA = [(16000000,16),(16000000,128),(16000000,256),(16000000,512),(16000000,1024)]
BAND = (5/3, 2.4)
for w in W:
    print('=== weight', w)
    for g in ('SEED_SET','GROWN_HASH','LATE_NARROW','LATE_WIDE','SEED_SINGLE'):
        line=[]; passes=0
        for (n,r) in CELLS+EXTRA:
            vals=[group_value(data[w,t][n],g,r) for t in TAPES['heldout']]
            s=order_ci(vals,.95)
            m=s['median']
            if (n,r) in CELLS and s['n']>=8 and m is not None and BAND[0]<=m<=BAND[1]: passes+=1
            line.append(f"{n//1000000 if n>=1e6 else n/1e6}M r{r}:{'--' if m is None else f'{m:.3f}'}({s['n']})")
        print(f"{g:12s} grade {passes}/7 | "+' '.join(line))
    # paired difference grown - seed at 16M
    for r in (16,32,64):
        d=[]
        for t in TAPES['heldout']:
            row=data[w,t][16000000]
            a=group_value(row,'GROWN_HASH',r); b=group_value(row,'SEED_SET',r)
            if a is not None and b is not None: d.append(a-b)
        s=order_ci(d,1-0.05/3)
        print(f"  paired G-S 16M r{r}: n={s['n']} median={s['median']:.4f} [{s.get('lo',float('nan')):.4f},{s.get('hi',float('nan')):.4f}] k={s.get('k')} cov={s.get('coverage',0):.5f}")

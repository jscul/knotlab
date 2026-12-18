from claim4 import *
# binned medians of alpha and fill by x (held-out, pooled), all three windows
for r in (16,32,64):
    o=[q for q in hobs if q['r']==r]
    bins={}
    for q in o:
        row=hd[q['w'],q['t']][N]
        x=[z for z in roots_of(row)[q['name']][0]['ball']['mean_seed_shell']]
        fill=q['fill']/x[0]
        bins.setdefault(math.floor(q['x']/0.5)*0.5,[]).append((q['alpha'],fill))
    print(f"r{r}: " + ' '.join(f"{k:+.1f}:{np.median([a for a,_ in v]):.2f}/{np.median([f for _,f in v]):.2f}({len(v)})" for k,v in sorted(bins.items()) if len(v)>=20))
# 2r/S ranges
for r in (16,32,64):
    o=[q for q in hobs if q['r']==r]
    for lo,hi in ((1/16,1/8),(1/4,1/2),(1/2,8)):
        v=[q['alpha'] for q in o if lo<=2*r/q['S']<hi]
        print(f"  r{r} 2r/S in [{lo:.3f},{hi:.3f}): n={len(v)} median={np.median(v) if v else float('nan'):.2f}")
# epochs at 3748 16M 64->128
data=hd
for r in (16,32,64):
    print('epochs r',r, ' '.join(f"E{k}:{order_ci([group_value(data[3748,t][N],f'E{k}',r) for t in TAPES['heldout']],.95)['median']:.2f}" for k in range(1,8)))

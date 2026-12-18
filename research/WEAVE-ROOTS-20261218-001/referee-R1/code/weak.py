from refcore import *
import random
from scipy import stats
import numpy as np
data = load('heldout')
w=3748; n=16000000; r=64
rows=[]
for t in TAPES['heldout']:
    row=data[w,t][n]
    a=group_value(row,'GROWN_HASH',r); b=group_value(row,'SEED_SET',r)
    per=[]
    for v in row['grown_names']:
        gb=[x for x in row['grown_balls'] if x['name']==v][0]
        per.append((v, gb['selvage_at_birth'], alpha_full(row['root_curves'][str(v)],r,n,1)))
    rows.append((t,a,b,a-b,per))
d=np.array([x[3] for x in rows])
print('n',len(d),'positive',int((d>0).sum()),'negative',int((d<0).sum()))
print('sorted diffs', np.round(np.sort(d),3))
# sign test p-value two-sided
k=int((d>0).sum()); print('sign test p two-sided', stats.binomtest(k,len(d),.5).pvalue)
print('wilcoxon', stats.wilcoxon(d))
# order intervals at several coverages
for c in (.95,1-.05/3,.99,.995):
    s=order_ci(d,c); print(c, s)
# bootstrap percentile for median (seeded)
rng=np.random.default_rng(20261218)
bs=[np.median(rng.choice(d,len(d))) for _ in range(20000)]
print('bootstrap median 0.833% 99.167%', np.percentile(bs,[0.8333,99.1667]), '2.5/97.5', np.percentile(bs,[2.5,97.5]))
# leave-one-out
lo=[order_ci(np.delete(d,i),1-.05/3)['lo'] for i in range(len(d))]
print('leave-one-out lower bound min/max', min(lo), max(lo))
# leave two out worst
import itertools
lo2=min(order_ci(np.delete(d,[i,j]),1-.05/3)['lo'] for i,j in itertools.combinations(range(len(d)),2))
print('leave-two-out min lower bound', lo2)
# grown roots by selvage at birth
print('per-root grown readings (selvage at birth, alpha)')
allr=[p for x in rows for p in x[4]]
nar=[a for (_,s,a) in allr if a is not None and s<256]; wid=[a for (_,s,a) in allr if a is not None and s>=256]
print(' roots with selvage<256:',len(nar),'median',np.median(nar) if nar else None,' >=256:',len(wid),'median',np.median(wid))
print(' unprotected grown roots', sum(1 for (_,s,a) in allr if a is None))
# how many histories have both grown roots wide
for x in rows[:48]:
    pass
# seed per-history values
sv=np.array([x[2] for x in rows]); gv=np.array([x[1] for x in rows])
print('seed per-history sorted', np.round(np.sort(sv),2))
print('grown per-history sorted', np.round(np.sort(gv),2))
# unpaired: Mann-Whitney
print('mannwhitney', stats.mannwhitneyu(gv,sv))

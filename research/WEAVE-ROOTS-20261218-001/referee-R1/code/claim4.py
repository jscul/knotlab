from refcore import *
import numpy as np, json
from scipy import stats
N=16000000
def roots_of(row):
    """distinct single-name roots (name -> record) from every added group"""
    out={}
    for x in row['seed_single']: out.setdefault(x['name'],(x,'SEED_SINGLE'))
    for x in row['grown_balls']: out.setdefault(x['name'],(x,'GROWN'))
    for k,e in enumerate(row['epochs']):
        for x in e['roots']: out.setdefault(x['name'],(x,f'E{k+1}'))
    for g in ('late_narrow','late_wide'):
        for x in row[g]: out.setdefault(x['name'],(x,g.upper()))
    return out
def root_obs(cohort):
    data=load(cohort); obs=[]
    for (w,t),rows in data.items():
        row=rows[N]
        for name,(x,grp) in roots_of(row).items():
            b=x['ball']
            for r in (16,32,64):
                a=alpha_trunc(b,x['clearance'],r,N,1)
                if a is None: continue
                j=int(math.log2(2*r)); k=j+1
                S=b['mean_seed_shell'][k]
                obs.append(dict(w=w,t=t,name=name,grp=grp,r=r,alpha=a,x=math.log2(2*r/S),S=S,
                    medsel=b['median_selvage_at_birth'][k],own=x['selvage_at_birth'],
                    fill=b['own_shell'][k], epoch=None if name<3 else int(np.searchsorted([3,64,512,4096,32768,262144,2097152,16777216],name,side='right')-1)))
    return data,obs
dd,dobs=root_obs('discovery')
hd,hobs=root_obs('heldout')
for r in (16,32,64):
    o=[q for q in hobs if q['r']==r]
    a=np.array([q['alpha'] for q in o]); x=np.array([q['x'] for q in o])
    ms=np.log2([q['medsel'] for q in o]); ow=np.log2([q['own'] for q in o])
    print(f"r{r}: n={len(o)} spearman(a,x)={stats.spearmanr(a,x)[0]:.3f} (a,log medsel)={stats.spearmanr(a,ms)[0]:.3f} (a,log own)={stats.spearmanr(a,ow)[0]:.3f}")
    small=a[x<math.log2(0.05)]
    print(f"   2r/S<0.05: n={len(small)} median={np.median(small):.3f}")
# fit on discovery (floor bins of width .5, >=5 roots)
def fit(obs,r,keyf):
    bins={}
    for q in obs:
        if q['r']!=r: continue
        bins.setdefault(keyf(q),[]).append(q['alpha'])
    return {k:float(np.median(v)) for k,v in bins.items() if len(v)>=5}
fl=lambda q: math.floor(q['x']/0.5)*0.5
sealed=json.load(open(STUDY/'results/discovery_sealed.json'))['fit']
for r in (16,32,64):
    f=fit(dobs,r,fl)
    s={float(k):v for k,v in sealed[str(r)]['fit_x'].items()}
    common=set(f)&set(s)
    print(f"r{r}: my bins {len(f)} sealed {len(s)} common {len(common)} maxdiff {max(abs(f[k]-s[k]) for k in common):.2e} only-mine {sorted(set(f)-set(s))} only-sealed {sorted(set(s)-set(f))}")
    # held-out MAE
    o=[q for q in hobs if q['r']==r]
    err=[abs(q['alpha']-f[fl(q)]) for q in o if fl(q) in f]
    print(f"   heldout MAE x-curve: {np.median(err):.3f} over {len(err)} of {len(o)}")
    # x+epoch
    fe=fit(dobs,r,lambda q:(fl(q),q['epoch']))
    err2=[(abs(q['alpha']-f[fl(q)]),abs(q['alpha']-fe[(fl(q),q['epoch'])])) for q in o if fl(q) in f and (fl(q),q['epoch']) in fe]
    e1=np.median([a for a,b in err2]); e2=np.median([b for a,b in err2])
    print(f"   x vs x+epoch on common {len(err2)}: {e1:.4f} vs {e2:.4f}  improvement {e1-e2:.4f}")
    # seed residual per history (seed set: S = B(2r)/(2r+1)), full curve
    res=[]
    for (w,t),rows in hd.items():
        row=rows[N]; a=alpha_full(row['seed_set'],r,N,3)
        if a is None: continue
        B=row['seed_set']['counts'][str(2*r)]; xs=math.log2(2*r/(B/(2*r+1)))
        k=math.floor(xs/0.5)*0.5
        if k in f: res.append(a-f[k])
    s=order_ci(res,.95)
    print(f"   seed residual: n={s['n']} median={s['median']:.3f} [{s['lo']:.3f},{s['hi']:.3f}]")
# fill share by x bin at r=32
# attribution contrasts pooled over weights
print('--- attribution (pooled over weights, 95%)')
for r in (32,64):
    for (ga,gb) in (('LATE_NARROW','SEED_SET'),('LATE_WIDE','LATE_NARROW'),('LATE_WIDE','SEED_SET')):
        d=[];perw={}
        for (w,t),rows in hd.items():
            row=rows[N]; a=group_value(row,ga,r); b=group_value(row,gb,r)
            if a is not None and b is not None: d.append(a-b); perw.setdefault(w,[]).append(a-b)
        s=order_ci(d,.95)
        sep = abs(s['median'])>=0.25 and (s['lo']>0 or s['hi']<0)
        mat = -0.30<=s['lo'] and s['hi']<=0.30
        print(f"r{r} {ga}-{gb}: n={s['n']} median={s['median']:.3f} [{s['lo']:.3f},{s['hi']:.3f}] {'SEPARATED' if sep else 'MATCHED' if mat else 'UNRESOLVED'} perweight " + ' '.join(f"{w}:{np.median(v):.3f}" for w,v in sorted(perw.items())))

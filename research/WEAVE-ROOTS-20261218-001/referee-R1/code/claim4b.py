from claim4 import *
def nodeep(obs, data):
    out=[]
    for q in obs:
        row=data[q['w'],q['t']][N]
        if q['grp']=='GROWN' and q['name'] not in row['grown_names']: continue
        out.append(q)
    return out
h2=nodeep(hobs,hd); d2=nodeep(dobs,dd)
for r in (16,32,64):
    o=[q for q in h2 if q['r']==r]
    a=np.array([q['alpha'] for q in o]); x=np.array([q['x'] for q in o])
    print(f"no-deepest r{r}: n={len(o)} spearman={stats.spearmanr(a,x)[0]:.4f} medsel={stats.spearmanr(a,np.log2([q['medsel'] for q in o]))[0]:.4f} own={stats.spearmanr(a,np.log2([q['own'] for q in o]))[0]:.4f}")
    s={float(k):v for k,v in sealed[str(r)]['fit_x'].items()}
    f=fit(d2,r,fl); print('   fit equals sealed:', set(f)==set(s) and max(abs(f[k]-s[k]) for k in f)<1e-12)
    res=[]
    for (w,t),rows in hd.items():
        row=rows[N]; a_=alpha_full(row['seed_set'],r,N,3)
        if a_ is None: continue
        B=row['seed_set']['counts'][str(2*r)]; xs=math.log2(2*r/(B/(2*r+1)))
        k=math.floor(xs/0.5)*0.5
        kk=min(s,key=lambda z:abs(z-k))
        res.append(a_-s[kk])
    q=order_ci(res,.95); print(f"   seed residual (sealed, nearest bin): n={q['n']} median={q['median']:.3f} [{q['lo']:.3f},{q['hi']:.3f}]")

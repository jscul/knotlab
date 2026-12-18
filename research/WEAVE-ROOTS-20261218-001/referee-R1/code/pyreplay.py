"""Independent numpy reconstruction from the archived producer's written knots (prefix mode):
selvage length at birth, steps from the seed, clearance, hash-ranked root choices, step balls to 512 and the
added per-ball fields; compared with the study driver's raw row at the same checkpoint."""
import gzip, json, subprocess, sys, hashlib, time, re
import numpy as np
from pathlib import Path
B=Path(__file__).parent/'bin'; STUDY=Path('/home/jscul/p-vs-np-contact-first/research/WEAVE-ROOTS-20261218-001')
M64=(1<<64)-1
def seed_for(t): return int.from_bytes(hashlib.sha256(f'WEAVE-ROOTS-20261218-001|accretion|tape_{t:02d}'.encode()).digest()[:8],'big')
def mixv(x):
    x=x.astype(np.uint64)
    with np.errstate(over='ignore'):
        x=(x^(x>>np.uint64(30)))*np.uint64(0xbf58476d1ce4e5b9)
        x=(x^(x>>np.uint64(27)))*np.uint64(0x94d049bb133111eb)
        return x^(x>>np.uint64(31))
def lowest(seed,salt,cands,k):
    r=mixv(np.uint64(seed^salt)^cands.astype(np.uint64))
    o=np.lexsort((cands,r))[:k]
    return [int(v) for v in cands[o]]
def bfs(indptr,indices,n,sources,limit=None):
    dist=np.full(n,-1,np.int64); src=np.array(sources,np.int64); dist[src]=0
    front=src; d=0; shells=[len(src)]
    while len(front) and (limit is None or d<limit):
        starts=indptr[front]; ends=indptr[front+1]; lens=ends-starts
        idx=np.repeat(starts-np.cumsum(np.r_[0,lens[:-1]]),lens)+np.arange(lens.sum())
        nb=np.unique(indices[idx]); nb=nb[dist[nb]<0]
        if not len(nb): break
        d+=1; dist[nb]=d; front=nb; shells.append(len(nb))
    return dist,shells
def run(t,n,w=3748):
    t0=time.time()
    out=subprocess.run([str(B/'fine_accretion'),str(w),str(seed_for(t)),str(n),'prefix'],capture_output=True,check=True).stdout
    head=json.loads(out[:out.index(b',"knots":')]+b'}')
    body=out[out.index(b'"knots":')+8:]
    knots=np.array(re.sub(rb'[\[\]]',b' ',body.rstrip()[:-1]).replace(b' ',b'').split(b',') if False else np.fromstring(re.sub(rb'[\[\]\}]',b' ',body).decode(),sep=',',dtype=np.int64)).reshape(-1,3)
    assert len(knots)==head['writes'], (len(knots),head)
    # pairs, first/second occurrence -> selvage length after each write
    P=np.stack([knots[:,0]*(1<<32)+knots[:,1],knots[:,0]*(1<<32)+knots[:,2],knots[:,1]*(1<<32)+knots[:,2]],1).ravel()
    u,first,cnts=np.unique(P,return_index=True,return_counts=True)
    assert cnts.max()<=2
    delta=-np.ones(len(P),np.int64); delta[first]=1
    L=np.cumsum(delta.reshape(-1,3).sum(1))
    # birth write of each name = first write holding it
    names,firstpos=np.unique(knots.ravel(),return_index=True)
    assert len(names)==n and names[-1]==n-1
    born_write=firstpos//3; born_selvage=L[born_write]
    # adjacency over every pair ever written
    a=(u>>32).astype(np.int64); b=(u&((1<<32)-1)).astype(np.int64)
    src=np.r_[a,b]; dst=np.r_[b,a]; o=np.argsort(src,kind='stable'); src=src[o]; dst=dst[o]
    indptr=np.searchsorted(src,np.arange(n+1)); indices=dst
    held=u[cnts==1]; sel=np.unique(np.r_[(held>>32),(held&((1<<32)-1))]).astype(np.int64)
    assert len(sel)==L[-1]
    from_seed,seed_shells=bfs(indptr,indices,n,[0,1,2])
    depth,_=bfs(indptr,indices,n,sel)
    seed=seed_for(t)
    v=np.arange(3,n,dtype=np.int64)
    grown=lowest(seed,0xa4093822299f31d0,v,2)
    edges=[3,64,512,4096,32768,262144,2097152,16777216]
    epochs=[lowest(seed,0x6a09e667f3bcc908,v[(v>=lo)&(v<min(hi,n))],8) if lo<n else [] for lo,hi in zip(edges,edges[1:])]
    late=v[v>=1048576]
    narrow=lowest(seed,0xbb67ae8584caa73a,late[born_selvage[late]<128],8)
    wide=lowest(seed,0x3c6ef372fe94f82a,late[born_selvage[late]>=2048],8)
    raw={r['names']:r for r in map(json.loads,gzip.open(STUDY/f'raw/heldout/w{w}_t{t:02d}.jsonl.gz','rt'))}[n]
    checks={}
    checks['write_hash_writes']=raw['knots']==head['writes'] and raw['write_hash']==head['write_hash']
    checks['selvage']=raw['selvage']==len(sel)
    checks['seed_ecc']=raw['seed_set']['eccentricity']==len(seed_shells)-1
    checks['seed_clear']=raw['seed_set']['clearance']==int(depth[[0,1,2]].min())
    cum=np.cumsum(seed_shells); checks['seed_counts']=all(int(cum[int(k)])==c for k,c in raw['seed_set']['counts'].items())
    checks['grown']=raw['grown_names']==grown
    checks['epochs']=[ [r['name'] for r in e['roots']] for e in raw['epochs']]==epochs
    checks['late_narrow']=[r['name'] for r in raw['late_narrow']]==narrow
    checks['late_wide']=[r['name'] for r in raw['late_wide']]==wide
    lv=np.sort(from_seed[sel]); q=lambda k: int(lv[min(len(lv)-1,k*len(lv)//4)])
    checks['selvage_from_seed']=raw['selvage_from_seed']==[int(lv[0]),q(1),q(2),q(3),int(lv[-1])]
    # per-root checks over every added root
    roots=raw['seed_single']+raw['grown_balls']+[r for e in raw['epochs'] for r in e['roots']]+raw['late_narrow']+raw['late_wide']
    seed_prefix=np.r_[0,np.cumsum(seed_shells)]
    bad=[]
    for r in roots:
        x=r['name']
        ok = r['selvage_at_birth']==int(born_selvage[x]) and r['clearance']==int(depth[x]) and r['from_seed']==int(from_seed[x])
        dist,sh=bfs(indptr,indices,n,[x],limit=512)
        cum=np.cumsum(sh)
        ok &= all(int(cum[int(k)])==c for k,c in r['ball']['counts'].items())
        ok &= r['ball']['reached']==len(sh)-1
        # dyadic fields
        for j,rad in enumerate([0]+[2**i for i in range(10)]):
            if rad>len(sh)-1: break
            inball=np.nonzero((dist>=0)&(dist<=rad))[0]
            bs=born_selvage[inball]; fs=from_seed[inball]
            exp=dict(min_birth=int(inball.min()),max_birth=int(inball.max()),min_selvage_at_birth=int(bs.min()),
                     median_selvage_at_birth=int(np.partition(bs,len(bs)//2)[len(bs)//2]),min_from_seed=int(fs.min()),
                     max_from_seed=int(fs.max()),own_shell=int((fs==from_seed[x]).sum()))
            for k,e in exp.items():
                if r['ball'][k][j]!=e: ok=False
            lo,hi=int(fs.min()),int(fs.max())
            if abs(r['ball']['mean_seed_shell'][j]-(seed_prefix[hi+1]-seed_prefix[lo])/(hi-lo+1))>1e-9*max(1,r['ball']['mean_seed_shell'][j]): ok=False
        if not ok: bad.append(x)
    checks['roots_checked']=len(roots); checks['roots_bad']=bad
    print(f"tape {t} N={n} weight {w}: {checks}  ({time.time()-t0:.0f}s)",flush=True)
if __name__=='__main__':
    n=int(sys.argv[1])
    for t in map(int,sys.argv[2:]): run(t,n)

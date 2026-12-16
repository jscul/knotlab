"""Classify all internal moves at fixed entrance using forward projection."""
import sys,json
from itertools import combinations
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import law
from sections import check

before=[(1,2),(3,4),(5,6),(7,13)]
tail=[(9,15),(10,11),(43,44),(45,46),(47,49),(48,55)]
protected={9,10,11,15}

def classify(h,p):
    u=law.pay(h,*p,31)
    if not u:return 'absent'
    if set(p)&protected:return 'spent'
    for k,pair in enumerate(tail,6):
        assert set(pair)<=set(law.labels(u))
        u=law.pay(u,*pair,6*k+1)
        if not u:return 'refused'+str(k)
        if k==7:
            assert law.weights(u,43) in ([2,4],[1,2,3,4,5])
    return 'yes'

def group(p):
    return ''.join("ABCD"[(i-7)//6] for i in p)

def run(pilot):
    state=[]
    checks=[]
    for b in (0,1):
        h=law.place(tuple(int(i%2==b and i not in (0,6)) for i in range(7)),6)
        checks.append(check(6,{format(i,'06b') for i in range(1,63) if i.bit_count()%2==b}))
        for j,p in enumerate(before,1):
            h=law.pay(h,*p,6*j+1)
            assert h
        state.append(h)
    assert all(t['is_knot'] for t in checks)
    live=law.labels(state[0])
    assert live==law.labels(state[1])
    pairs=list(combinations(sorted(live),2))
    if pilot:pairs=[(14,19),(8,14)]+pairs[:10]
    counts=Counter()
    rows=[]
    for p in pairs:
        a,b=[classify(h,p) for h in state]
        assert a!='yes' or b=='yes'
        counts[(group(p),a,b)]+=1
        rows.append(dict(pair=p,group=group(p),even=a,odd=b))
    return dict(canonical=checks,rows=rows,counts=[[*k,v] for k,v in sorted(counts.items())])

if __name__=='__main__':print(json.dumps(run('--pilot' in sys.argv),sort_keys=True,separators=(',',':')))

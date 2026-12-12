"""Integer witness for the separate signed comparison. No numerical tolerances."""
from itertools import product
from math import prod
from random import Random
from subprocess import run
import json
import os
import sys

def basis(seed):
    # The first row of I-2ww'/w'w, w=(2,-1,...,-1), is all thirds.
    v = [2]+[-1]*8
    a = [[6*(i==j)-x*y for j,y in enumerate(v)] for i,x in enumerate(v)]
    d = 6
    rng = Random(seed)
    for _ in range(2):
        w = [0]+[rng.randrange(1,10) for _ in range(8)]
        t = sum(x*x for x in w)
        a = [[t*a[i][j]-2*w[i]*sum(w[k]*a[k][j] for k in range(9)) for j in range(9)] for i in range(9)]
        d *= t
    assert a[0] == [d//3]*9
    for i,j in product(range(9), repeat=2):
        assert sum(x*y for x,y in zip(a[i],a[j])) == d*d*(i==j)
    return d,a

def differences(potentials, missing):
    i,j,k = (p for p in range(4) if p!=missing)
    return 3*((potentials[j]-potentials[i])%3) + (potentials[k]-potentials[i])%3

def main(pilot):
    ds,tables = zip(*(basis(100+j) for j in range(4)))
    rows = [tuple(differences((0,)+x,i) for i in range(4)) for x in product(range(3), repeat=3)]
    assert len(set(rows))==27
    values={}
    for a in product(range(3 if pilot else 9), repeat=4):
        values[a] = sum(prod(t[u][v] for t,u,v in zip(tables,a,b)) for b in rows)
    mismatches=[a for a,z in values.items() if (z==0)!=(sum(x!=0 for x in a)==1)]
    if pilot: print("pilot mismatches",len(mismatches))
    assert not mismatches
    if pilot: return
    assert sum(z*z for z in values.values())==27*prod(ds)**2
    good=[a for a,z in values.items() if z]
    projections=[len({a[:i]+a[i+1:] for a in good}) for i in range(4)]
    assert projections==[9**3]*4
    cl='; '.join(' '.join(('~' if i==j else '')+s for j,s in enumerate('ABCD')) for i in range(4))
    p=run([sys.executable,'-B','-m','knotlab','check','--cnf',cl,'--loops','A','B','C','--contact','D','--json'],env={**os.environ,'PYTHONPATH':'tools'},capture_output=True,text=True,check=True)
    ans={'scales':ds,'nonzero':len(good),'positive':sum(z>0 for z in values.values()),'negative':sum(z<0 for z in values.values()),'smallest_nonzero_abs':min(abs(x) for x in values.values() if x),'largest_abs':max(map(abs,values.values())),'projections':projections,'boolean_support':json.loads(p.stdout)}
    print(json.dumps(ans,indent=2))
if __name__=='__main__': main('--pilot' in sys.argv)

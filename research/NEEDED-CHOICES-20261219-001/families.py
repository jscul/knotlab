"""Compose actual local sign tables and check single-letter changes at a fixed exterior."""
from choices import local, masks, bit
from itertools import product
from functools import cache
from collections import Counter
import json, sys

tables = [local(11,mode)[0] for mode in [0,1]]
# Erasure spends names in the first child of X,Y. Use the second X child to signal.
@cache
def state(mode, erase, children):
    if children:
        ds = {1^a^b^c for a,b,c in product(*children,[0,1]) if not a*b*c}
    else:
        ds = {1}
    table = masks(tables[mode],11) if erase else tables[mode]
    allowed = {w:v for w,v in table.items() if bit(w,4) in ds}
    sign_set = tuple(sorted(set(allowed.values())))
    can_change = any(allowed.get(w^(1<<6)) == 1-v for w,v in allowed.items())
    return sign_set, can_change

def node(z, removed, n):
    below = []
    if n>1:
        h = n//2
        below = [node(z>>j, removed>>j, h)[0] for j in (1,h+1)]
    return state(z&1, removed&1, tuple(below))

def audit(height):
    n = 2**height-1
    flags = [node(z,0,n) for z in range(1<<n)]
    rows = set()
    for z in range(1<<n):
        row=[]
        for m in range(1<<n):
            signs, can_change = node(z,m,n)
            assert 1 in signs
            assert can_change == (0 in signs) == bool(z & ~m)
            row.append(can_change)
        rows.add(tuple(row))
    assert len(rows)==1<<n
    # The two spare groups can realize either remaining total. Moving one
    # letter in each root preserves that total jointly.
    ans={(a,b):flags[a][1] and flags[b][1] for a,b in product(range(1<<n),repeat=2)}
    assert all(v==bool(a and b) for (a,b),v in ans.items())
    changes=Counter(sum(ans[a,b]!=ans[a^(1<<i),b] for i in range(n))+
                    sum(ans[a,b]!=ans[a,b^(1<<i)] for i in range(n)) for a,b in ans)
    return dict(height=height,choices_per_family=n,distinct_masked_rows_per_family=len(rows),
                paid=sum(ans.values()),settings=len(ans),reversals=dict(sorted(changes.items())))

def release():
    triple={w for w in range(8) if w.bit_count()%2==1 and w!=7}
    assert {w for w in triple if w^3 in triple}=={1,2}
    # After one double on a six, check every pair among its ten names.
    sizes=[]
    for b in range(2):
        t={w for w in range(1024) if w.bit_count()%2==1-b and 0<(w>>4)<63
           and (0<(w&15)<15 or (w>>4).bit_count()%2==0)}
        sizes.append(len(t))
        assert all(any(w^(1<<i)^(1<<j) in t for w in t) for i in range(10) for j in range(i))
    return sizes

if __name__=='__main__':
    print(json.dumps(dict(waiting=release(),checks=[audit(i) for i in
        ([1,2] if '--pilot' in sys.argv else [1,2,3])]),indent=2))

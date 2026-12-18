"""The law's engine (COMBINE-AGAIN-20261215-001/words.py, copied) with the rule as a parameter.

KEEP_W in the environment names the allowed counts of ones of the eight-place rule (default the law's own 0,1,3,5,7,8).
Changes from words.py: the seed's missing counts are those outside W; a payment keeps a row when the count is in W; the
assertion that the first and last rows are empty is dropped.  Everything else is unchanged.
"""
import os
W = frozenset(int(k) for k in os.environ.get('KEEP_W', '0,1,3,5,7,8').split(','))

from functools import cache
from fractions import Fraction as F
from itertools import product, combinations
from math import comb

# Descending variable order. Two equal nonempty successors never arise:
# an allowed path here is a MISSING word, and two such words cannot differ in one bit.
nodes=[(0,0,0),(0,1,1)]
@cache
def node(i,a,b):
    if not a and not b:
        return 0
    assert a!=b and nodes[a][0]<i and nodes[b][0]<i
    nodes.append((i,a,b))
    return len(nodes)-1

@cache
def intersect(a,b):
    if a==b:return a
    if not a or not b:return 0
    i,x,y=nodes[a]
    j,u,v=nodes[b]
    assert i==j>0
    return node(i,intersect(x,u),intersect(y,v))

@cache
def fixes(root,marked):
    if not marked or not root:return root
    i,a,b=nodes[root]
    (j,v),*rest=marked
    assert i>=j>0
    if i==j:return fixes(b if v else a,tuple(rest))
    return node(i,fixes(a,marked),fixes(b,marked))

def cofactors(h,x,y):
    return {bits:fixes(h,tuple(sorted(zip((x,y),bits),reverse=True))) for bits in product(range(2),repeat=2)}

def swap(h,x,y):
    z=cofactors(h,x,y)
    return z[0,1]==z[1,0]

def place(roots,top):
    # Add a word of length len(roots)-1 by its actual number of ones.
    if len(roots)==1:return roots[0]
    return node(top,place(roots[:-1],top-1),place(roots[1:],top-1))

def seed():
    return place(tuple(int(i not in W) for i in range(9)),8)

@cache
def pay(h,x,y,first):
    z=cofactors(h,x,y)
    rows=[]
    for w in range(7):
        # A new word is missing when every completion the new rule allows is missing at the same remaining letters.
        candidates=[v for bits,v in z.items() if (w+sum(bits)) in W]
        assert candidates, 'a knot rule always allows some completion'
        t=candidates[0]
        for v in candidates[1:]:
            t=intersect(t,v)
        rows.append(t)
    return place(tuple(rows),first+5)

@cache
def common(a,b):
    if not a or not b:return False
    if a==b:return True
    i,x,y=nodes[a]
    j,u,v=nodes[b]
    assert i==j>0
    return common(x,u) or common(y,v)

@cache
def differs_once(a,b):
    """Union of names where two supported words can differ on that one name."""
    if not a or not b or a==b:return 0
    i,x,y=nodes[a]
    j,u,v=nodes[b]
    assert i==j>0
    here=(1<<i) if common(x,v) or common(y,u) else 0
    return here | differs_once(x,u) | differs_once(y,v)

def positions(n):
    while n:
        low=n&-n
        yield low.bit_length()-1
        n-=low

def issue(x):
    # Each issued six has one recorded origin. The original eight have origin 0.
    return 0 if x<=8 else (x-9)//6+1

def labels(root):
    names=[]
    while root>1:
        i,a,b=nodes[root]
        root=a or b
        names.append(i)
    return names

@cache
def menu(root):
    # Every visited node shares one fixed prefix. A first change at i leaves
    # exactly one further change to locate between its two possible suffixes.
    live=labels(root)
    adj={i:0 for i in live}
    seen={0,1}
    pending=[root]
    while pending:
        h=pending.pop()
        if h in seen:continue
        seen.add(h)
        i,a,b=nodes[h]
        adj[i]|=differs_once(a,b)
        pending.extend([a,b])
    for i in reversed(live):
        for j in positions(adj[i]):
            assert i>j
            adj[j]|=1<<i
    deg={i:t.bit_count() for i,t in adj.items()}
    eligible=sum(d>0 for d in deg.values())
    total=sum(deg.values())//2
    assert sum(F(d,eligible*d) for d in deg.values() if d)==int(eligible>0)
    return adj,deg,eligible,total


"""Exact replay of missing words. Each binary choice retains the original living name.
No decomposition into independent parts, groups or assumed parity responses is used.
"""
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
    return place(tuple(int(i in (2,4,6)) for i in range(9)),8)

@cache
def pay(h,x,y,first):
    z=cofactors(h,x,y)
    rows=[]
    for w in range(7):
        # For a missing join every completion permitted by the new primitive
        # must be missing in the old relation at the SAME remaining letters.
        candidates=[v for bits,v in z.items() if (w+sum(bits))%2 or w+sum(bits) in (0,8)]
        t=candidates[0]
        for v in candidates[1:]:
            t=intersect(t,v)
        rows.append(t)
    assert not rows[0] and not rows[6]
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

def weights(h,first):
    @cache
    def count(n):
        if n<2:return n
        i,a,b=nodes[n]
        return count(a) | (count(b) << int(first<=i<first+6))
    assert set(range(first,first+6))<=set(labels(h))
    return list(positions(count(h)))

def witness(h,x,y):
    for (u,v),a in cofactors(h,x,y).items():
        b=cofactors(h,x,y)[1-u,1-v]
        t=intersect(a,b)
        if not t:continue
        l=[j for j,k in [(x,u),(y,v)] if k]
        while t>1:
            i,a,b=nodes[t]
            if not a:l.append(i)
            t=a or b
        return sorted(l)
    return None

def step(h,pair,first):
    x,y=pair
    adj,d,n,total=menu(h)
    assert x!=y and x in adj and y in adj
    a,b=d[x],d[y]
    permit=bool(adj[x]>>y & 1)
    nxt=pay(h,x,y,first)
    assert permit==bool(nxt)
    # Count all realizations in this origin pair, including within one issue.
    g=[k for k in d if issue(k)==issue(x)]
    j=[k for k in d if issue(k)==issue(y)]
    m=comb(len(g),2) if g==j else len(g)*len(j)
    assert len({d[k] for k in g})==len({d[k] for k in j})==1
    assert all(bool(adj[r]>>s&1)==permit for r in g for s in j if r!=s)
    prob=(F(1,a)+F(1,b))/n if permit else F(0)
    row=dict(pair=pair,eligible=n,offers=total,degrees=[a,b],slots=m,named=str(prob),
             origins=str(prob*m),stop=int(not n))
    if nxt:
        assert set(labels(nxt))==(set(d)-set(pair))|set(range(first,first+6))
    return nxt,row

def route(h,nextname,pairs):
    out=[]
    a=b=F(1)
    off=F(0)
    for k,p in enumerate(pairs):
        h,row=step(h,p,nextname+6*k)
        a*=F(row['named'])
        off+=b*(1-F(row['origins']))
        b*=F(row['origins'])
        out.append(row)
        if not h:
            assert k+1==len(pairs)
    assert b+off==1
    return h,dict(steps=out,named=str(a),origins=str(b),departure=str(off))

def solo(h,nextname,start):
    w=weights(h,start)
    t=[(start,start+1),(start+2,start+3),(start+4,nextname),(start+5,nextname+6)]
    end,z=route(h,nextname,t)
    assert bool(end)==any(k%2 for k in w)
    assert all(r['named']!='0' for r in z['steps'][:3])
    return dict(weights=w,**z)

def trial(h,nextname,x,y):
    z=step(h,(x,y),nextname)[1]
    z['ones']=witness(h,x,y)
    assert (z['ones'] is None)==(z['named']=='0')
    assert z['slots']==36
    return z

def initial():
    h=seed()
    return route(h,9,[(1,2),(3,9),(4,10)])

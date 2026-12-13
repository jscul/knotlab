"""Exact propagation on the incidence tree. No numerical matrix approximations."""
from functools import lru_cache
from math import gcd

# A state is counts of available names at knots, then blocks of incident knots.
# A lone knot has no blocks. Names are retained by knot and position in its residual list.
SEED = ((8,),())
ONE = (1,1,1)  # branch counts for an external letter, plus complement action
I = (1,0,0,1)


def adj(state):
    sizes,blocks = state
    edges = [[] for _ in range(len(sizes)+len(blocks))]
    for b,knots in enumerate(blocks,len(sizes)):
        for k in knots:
            edges[b].append(k)
            edges[k].append(b)
    return edges


def birth(state,i,j):
    sizes,blocks = state
    k = len(sizes)
    path = set()
    merged = {i,j,k}
    if i!=j:
        graph = adj(state)
        parent = {i:None}
        todo = [i]
        for u in todo:
            if u==j:
                break
            for v in graph[u]:
                if v not in parent:
                    parent[v] = u
                    todo.append(v)
        v = j
        while v!=i:
            b = parent[v]
            path.add(b-k)
            merged.update(blocks[b-k])
            v = parent[b]
    new = list(sizes)
    new[i] -= 1
    new[j] -= 1
    assert min(new)>=0
    new.append(6)
    rest = tuple(g for b,g in enumerate(blocks) if b not in path)
    return tuple(new),rest+(tuple(sorted(merged)),)


def tree_code(state):
    """Recursively nested tuples from the center(s), with different knot and block labels."""
    sizes,blocks = state
    graph = adj(state)
    n = len(graph)
    degree = [len(r) for r in graph]
    ends = [x for x,d in enumerate(degree) if d<=1]
    while n>2:
        nxt = []
        n -= len(ends)
        for x in ends:
            for y in graph[x]:
                degree[y] -= 1
                if degree[y]==1:
                    nxt.append(y)
        ends = nxt
    def label(v,prev):
        color = sizes[v] if v<len(sizes) else -1
        return color,tuple(sorted(label(w,v) for w in graph[v] if w!=prev))
    if len(ends)==1:
        return label(ends[0],None)
    i,j = ends
    return -2,tuple(sorted((label(i,j),label(j,i))))


def multiply(a,b):
    x,y,z,t = a
    u,v,r,s = b
    return x*u+y*r, x*v+y*s, z*u+t*r,z*v+t*s


@lru_cache(maxsize=50000)
def local(kind,arity,sides,path):
    """One equation with one or two open places. Integer counts include all side fillings."""
    a,b = 1,0
    minus = 1
    other = 1
    moving = 0
    for m,n,bit in sides:
        a,b = a*m+b*n,a*n+b*m
        minus *= m
        other *= n if bit else m
        moving |= bit
    target = 0 if kind else ((arity-1)&1)
    if target:
        a,b = b,a
    if len(path)==1:
        (p,) = path
        if kind:
            a -= minus
            if p:
                b -= other
            elif moving:
                a -= other
        assert min(a,b)>=0
        return a,b,p
    n = [a,b,b,a]
    joint = n.copy()
    if kind:
        t = 2*path[0]+path[1]
        n[0] -= minus
        joint[0] -= minus
        joint[3] -= minus
        if moving or t:
            n[t] -= other
        if moving or t not in (0,3):
            joint[t] -= other
            joint[3-t] -= other
    assert min(n+joint)>=0 and joint[0]==joint[3] and joint[1]==joint[2]
    return tuple(n),tuple(joint)


def fraction(n,m):
    g = gcd(n,m)
    return (n//g,m//g)


@lru_cache(maxsize=40000)
def ratios(P,Q,E,O):
    half = P+Q
    assert half and E<=P and O<=Q
    return fraction(Q-O,half),fraction(Q,half),fraction(E,2*half)


def measure(state):
    sizes,blocks = state
    graph = adj(state)
    return on_tree(sizes,[0]*len(sizes)+[1]*len(blocks),graph)


def on_tree(sizes,kinds,graph):
    k = len(sizes)
    paths = {}
    # A side message sums all assignments on the component facing away from the path.
    def ports(v,exclude):
        ext = sizes[v] if v<k else 0
        return tuple(sorted((ONE,)*ext+tuple(message(w,v) for w in graph[v] if w not in exclude)))
    def info(v):
        return kinds[v]==0,len(graph[v])+(sizes[v] if kinds[v]==0 else 0)
    def message(v,parent):
        key = (v,parent)
        if key not in paths:
            sides = ports(v,{parent})
            bit = sum(t[2] for t in sides)&1
            paths[key] = local(*info(v),sides,(bit,))
        return paths[key]
    def mid(v,prev,nxt):
        sides = ports(v,{prev,nxt})
        remove = (prev is None)+(nxt is None)
        if remove:
            t = list(sides)
            for _ in range(remove):
                t.remove(ONE)
            sides = tuple(t)
        path = tuple(1 if w is None else message(w,v)[2] for w in (prev,nxt))
        return local(*info(v),sides,path)
    # One traversal per starting knot, including comparisons at that same knot.
    values = {}
    mass = None
    def visit(src,v,prev,nacc,tacc):
        nonlocal mass
        if v<k and (v>src and sizes[v]>0 or v==src and sizes[v]>1):
            n,t = mid(v,prev,None)
            P,Q,S,T = multiply(nacc,n)
            E,O,R,U = multiply(tacc,t)
            assert P==T and Q==S and E==U and O==R
            if mass is None:
                mass = 2*(P+Q)
            assert mass==2*(P+Q)
            values[src,v] = ratios(P,Q,E,O)
        for w in graph[v]:
            if w!=prev:
                n,t = mid(v,prev,w)
                visit(src,w,v,multiply(nacc,n),multiply(tacc,t))
    for i,num in enumerate(sizes):
        if num:
            visit(i,i,None,I,I)
    return values,mass


HALF = (1,2)
def legal(v):
    a,b = v[0]
    assert 2*a<=b
    return 2*a<b

"""Necessary reduced shapes with adjacent ternary one-zero restrictions merged."""
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

BEFORE=Path(__file__).resolve().parents[2]/'TWO-COUNTS-20261212-001'
sys.path.insert(0,str(BEFORE/'tree'))
sys.path.insert(0,str(BEFORE/'reduced'))
from shapes import codes

C,P,Q,T=range(4)
KINDS=(C,P,Q,T)


def sites(n,kind,root):
    parent = int(not root)
    oddin = n % 2 if parent else 0
    def build(left,odd,sons):
        deg=parent+len(sons)
        arity=left+deg
        if arity>=3:
            if (kind==P or (kind==C and left+odd>=4 and left+2*deg+odd<=8)
                or (kind in (T,Q) and not left and not odd and (kind==Q or deg==4))):
                yield n,kind,left,sons
        if kind==C and 2*(deg+1)+odd>8 or kind==T and deg>=4:
            return
        start = sons[-1][0] if sons else 2
        stop = min(left,n//2 if root else n-1)
        for m in range(start,stop+1):
            more=odd+(m&1)
            if kind in (T,Q) and more or kind==C and 2*(deg+1)+more>8:
                continue
            for child in KINDS:
                if kind==child and kind in (P,Q):
                    continue
                if m%2 and child in (T,Q):
                    continue
                for son in branches(m,child):
                    if sons and son<sons[-1]:
                        continue
                    if root and m+m==n and (m,kind,left-m,sons)>son:
                        continue
                    yield from build(left-m,more,sons+(son,))
    yield from build(n,oddin,())


@cache
def branches(n,kind):
    return tuple(sites(n,kind,False))


def all_shapes(n):
    assert n%2==0 and n>=2
    if n==2:
        yield n,P,n,()
        return
    for kind in KINDS:
        yield from sites(n,kind,True)


def expand(shape):
    """Matrix oracle. Turn Q into a chain of C3 and insert binary P on reversing links."""
    sizes,kinds,graph=[],[],[]
    def new(t,d):
        sizes.append(d)
        kinds.append(int(t==P))
        graph.append([])
        return len(graph)-1
    def attach(x,y):
        graph[x].append(y)
        graph[y].append(x)
    def join(x,y):
        if not kinds[x] and not kinds[y]:
            z=new(P,0)
            attach(x,z)
            x=z
        attach(x,y)
    def visit(site,parent):
        n,kind,r,sons=site
        root=new(kind,r)
        if parent is not None:
            join(parent,root)
        for index,sub in enumerate(sons):
            if kind==Q and len(graph[root])==2 and index+1<len(sons):
                other=new(Q,0)
                join(root,other)
                root=other
            visit(sub,root)
        if kind==Q:
            assert len(graph[root])==3
    visit(shape,None)
    return tuple(sizes),kinds,graph


def blocks(t):
    """Arm partitions of all sites which refuse a triple. Coordinates are available names."""
    universe=frozenset(range(t[0]))
    out=[]
    def visit(site,start):
        n,k,r,ch=site
        span=frozenset(range(start,start+n))
        arms=[{x} for x in range(start,start+r)]
        if span!=universe:
            arms.append(universe-span)
        start+=r
        for son in ch:
            arms.append(visit(son,start))
            start+=son[0]
        if k==Q or k==C and len(arms)==4:
            out.append(tuple({x:i for i,a in enumerate(arms) for x in a}[x] for x in range(t[0])))
        return span
    visit(t,0)
    return out


def refusal(parts, i, j, k):
    return any(u[i]!=u[j] and u[j]!=u[k] and u[k]!=u[i] for u in parts)

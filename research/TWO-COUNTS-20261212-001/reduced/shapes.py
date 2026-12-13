"""Enumeration of reduced incidence expressions, including potentially unreachable ones."""
from functools import cache
from itertools import combinations
from collections import defaultdict
from math import prod

C,P = 0,1


def here(total,kind,root):
    """Enumerate rooted expressions with external count total. A branch has a parent place."""
    via = 0 if root else 1
    def incident(sons,left,odd):
        degree = via+len(sons)
        if left+degree>=3:
            if kind==P:
                yield total,kind,left,sons
            elif left+2*degree+odd<=8 and (left+degree>3 or not (odd+left)):
                yield total,kind,left,sons
        if kind==C and 2*(degree+1)+odd>8:
            return
        start = sons[-1][0] if sons else 2
        stop = min(left,total//2 if root else total-1)
        for size in range(start,stop+1):
            if kind==C and 2*(degree+1)+odd+(size&1)>8:
                continue
            for subtype in ((C,) if kind==P else (C,P)):
                for son in branches(size,subtype):
                    if sons and son<sons[-1]:
                        continue
                    if root and 2*size==total:
                        # Both adjacent centers are possible. Choose a single orientation.
                        other = (size,kind,left-size,sons)
                        if other>son:
                            continue
                    yield from incident(sons+(son,),left-size,odd+(size&1))
    yield from incident((),total,(total&1) if via else 0)


@cache
def branches(total,kind):
    return tuple(here(total,kind,False))


def all_shapes(n):
    assert n%2==0 and n>0
    if n==2:
        yield 2,P,2,()
        return
    for kind in (C,P):
        yield from here(n,kind,True)


def layout(shape):
    # Mark the retained groups in a reproducible order. Expand a C-C join by a two-place P.
    sizes,types,graph = [],[],[]
    def add(kind,count):
        sizes.append(count)
        types.append(kind)
        graph.append([])
        return len(sizes)-1
    def join(i,j):
        graph[i].append(j)
        graph[j].append(i)
    def walk(t):
        _,kind,count,children = t
        v = add(kind,count)
        for branch in children:
            w = walk(branch)
            if types[v]==types[w]==C:
                p = add(P,0)
                join(v,p)
                join(w,p)
            else:
                join(v,w)
        return v
    walk(shape)
    return tuple(sizes),types,graph


def leaves(shape):
    slots = []
    def visit(node):
        n,q,r,kids = node
        slots.extend([q]*r)
        for child in kids:
            visit(child)
    visit(shape)
    return len(slots)


def codes(tape,mapping=None):
    """Canonical labeled structure at the mass center, except a central tie on equal branches."""
    index = 0
    def rec(node):
        nonlocal index
        n,q,r,ch = node
        tag = -1
        if r:
            tag = index if mapping is None else mapping[index]
            index += 1
        parts = [rec(c) for c in ch]
        return n,q,r,tag,tuple(sorted(parts))
    code = rec(tape)
    n,q,r,tag,parts = code
    if parts and 2*parts[-1][0]==n:
        left = n//2,q,r,tag,parts[:-1]
        return tuple(sorted((left,parts[-1])))
    return code

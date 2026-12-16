"""Exact prices along the registered prefixes, with a disjoint first-departure sum."""
from fractions import Fraction as Q
from itertools import product, permutations, combinations_with_replacement
from functools import cache
from collections import Counter
from math import comb, prod
import sys

def records():
    for order in permutations("EFGH"):
        tag = {"U": 0}
        for k, x in enumerate(order, 1):
            tag[x] = k
        if not tag["E"] < min(tag["G"], tag["H"]):
            continue
        source = dict(E="UU", F="UU", G="EE", H="UE", T="FG")
        yield "".join(order), tuple(tuple(sorted(tag[q] for q in source[x])) for x in order+("T",))

def outside(arm):
    # D, B, C after the same two A names pay. Omit D when exhausted.
    size = dict(AB=(1,5,6), AA=(6,6), BB=(2,4,6))[arm]
    def good(row,t):
        d,b,c = (0,)*(3-len(row))+row
        if (sum(row)+t)%2 != 1 or c in (0,6):
            return False
        if arm=="AB":
            return t==0 and b not in (0,5)
        if arm=="AA":
            return b not in (0,6) and (not t or c%2==0)
        return (not t or d==1) and (c%2==0 or b not in (0,4))
    rows = list(product(*(range(n+1) for n in size)))
    return size,tuple({r for r in rows if good(r,t)} for t in range(2))

def change(row,i,x,j=None,y=0):
    w = list(row)
    w[i] += x
    if j is not None:
        w[j] += y
    return tuple(w)

@cache
def inside(prefix):
    if not prefix:
        return (6,),({(2,),(4,)},{(1,),(3,),(5,)})
    n,m = inside(prefix[:-1])
    i,j = prefix[-1]
    s = change(n,i,-1,j,-1)
    assert min(s)>=0
    nxt = []
    for rows in m:
        out = set()
        # Common remainder with both old fillings. New six mixed and of opposite parity.
        for z in product(*(range(k+1) for k in s)):
            for p in (0,1):
                if change(z,i,0,j,p) in rows and change(z,i,1,j,1-p) in rows:
                    out.update(z+(u,) for u in range(1,6) if u%2!=p)
        nxt.append(out)
    return s+(6,),tuple(nxt)

def pair(rows,i,j,n):
    if i==j:
        return any(0<r[i]<n[i] or change(r,i,2) in rows for r in rows)
    return any(change(r,i,1,j,v) in rows for r in rows for v in (-1,1))

def single(m,i):
    return any(change(r,i,v) in m[1] for r in m[0] for v in (-1,1))

def count(n,i,j):
    return comb(n[i],2) if i==j else n[i]*n[j]

@cache
def menu(arm,prefix):
    u,a = inside(prefix)
    v,b = outside(arm)
    n = u+v
    k = len(u)
    assert all(a) and sum(n)==18+4*len(prefix)
    deg = [0]*len(n)
    tags = {}
    for i,j in combinations_with_replacement(range(len(n)),2):
        if not count(n,i,j):
            continue
        if j<k:
            if not any(b[t] and pair(a[t],i,j,n) for t in (0,1)):
                continue
            typ=(i,j)
        elif i>=k:
            ok = [pair(r,i-k,j-k,v) for r in b]
            assert ok[0]
            typ = "erase" if b[1] and not ok[1] else "outside12"
        else:
            if not (single(a,i) and single(b,j-k)):
                continue
            typ = "mixed"
        tags[i,j]=typ
        deg[i]+=n[j]-(i==j)
        if i!=j:
            deg[j]+=n[i]
    # Spectators 24 and 6 have independent fixed parity, each with complete offers.
    eligible = 30+sum(s for s,d in zip(n,deg) if d)
    assert eligible==48+4*len(prefix)
    mass = Counter(spectators=Q(30,eligible))
    for (i,j),typ in tags.items():
        mass[typ]+=Q(count(n,i,j),eligible)*(Q(1,deg[i])+Q(1,deg[j]))
    assert sum(mass.values())==1
    return mass,tuple(d if size else 0 for d,size in zip(deg,n))

def charge(arm,paths):
    # Union of disjoint complete records, accounted also by first exit.
    exits = Counter()
    def visit(prefix,weight,subpaths):
        ends = [label for label,x in subpaths if x==prefix]
        if ends:
            assert len(ends)==len(subpaths)==1
            exits["paid"]+=weight
            return
        keys = {x[len(prefix)] for label,x in subpaths}
        mass,deg = menu(arm,prefix)
        for key,cost in mass.items():
            if key in keys:
                child = prefix+(key,)
                visit(child,weight*cost,[(l,x) for l,x in subpaths if x[:len(child)]==child])
            else:
                exits[key if isinstance(key,str) else "other-internal"]+=weight*cost
    visit((),Q(1),paths)
    assert sum(exits.values())==1
    return exits

def price(label,path):
    for arm in ("BB","AB","AA"):
        prices,ds=[],[]
        for h,key in enumerate(path):
            mass,deg = menu(arm,path[:h])
            prices.append(mass[key])
            ds.append(",".join(map(str,deg)))
        assert all(prices[:-1]) and bool(prices[-1])==(arm!="AB")
        print(arm,label," ".join(str(i)+str(j) for i,j in path),"=>",prod(prices))
        print(" conditional factors",*prices)
        print(" degrees",*ds)

if __name__=="__main__":
    known = list(records())
    assert len(known)==len(set(x for label,x in known))==8
    if "--pilot" in sys.argv:
        price(*known[0])
        sys.exit()
    for label,x in known:
        price(label,x)
    for arm in ("BB","AB","AA"):
        print(arm,"known family",charge(arm,known)["paid"])
    extra = ("short",((0,0),(0,0),(0,1),(0,2)))
    price(*extra)
    for arm in ("BB","AB","AA"):
        print(arm,"first departure or paid")
        result = charge(arm,known+[extra])
        for typ in ("spectators","outside12","erase","mixed","other-internal","paid"):
            print(" ",typ,result[typ])
        print("  stop 0")
        assert result["paid"]==charge(arm,known)["paid"]+charge(arm,[extra])["paid"]
        print("  not in the two events",1-result["paid"])

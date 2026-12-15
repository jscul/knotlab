"""Direct existential joins and integer model counts, independent of the incidence-tree formulas."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import comb
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent / 'WHY-EIGHT-20261215-001' / 'checks'))
from start import verdict,by_weight


class Diagram:
    def __init__(self):
        self.nodes = [(10000,0,0),(10000,1,1)]
        self.lookup = {}

    def make(self,x,a,b):
        if a==b:
            return a
        key = x,a,b
        if key not in self.lookup:
            self.lookup[key] = len(self.nodes)
            self.nodes.append(key)
        return self.lookup[key]

    def law(self,names,ones=0):
        if not names:
            return int(ones%2==1 or ones in (0,8))
        return self.make(names[0],self.law(names[1:],ones),self.law(names[1:],ones+1))

    @lru_cache(None)
    def op(self,u,v,either=False):
        if u==v:
            return u
        if u<2:
            return (u or v) if either else (u and v)
        if v<2:
            return self.op(v,u,either)
        i,a,b = self.nodes[u]
        j,c,d = self.nodes[v]
        if i<j:
            c=d=v
        if j<i:
            a=b=u
        return self.make(min(i,j),self.op(a,c,either),self.op(b,d,either))

    @lru_cache(None)
    def forget(self,u,x):
        i,a,b = self.nodes[u]
        if i>x:
            return u
        if i==x:
            return self.op(a,b,True)
        return self.make(i,self.forget(a,x),self.forget(b,x))

    def pay(self,u,x,y,fresh):
        return self.forget(self.forget(self.op(u,self.law(tuple(sorted((x,y)+fresh)))),x),y)

    def sections(self,u,positions):
        # All binary assignments at once. Preserve 0 and 1 as leaves.
        pos = {x:1<<j for j,x in enumerate(positions)}
        n = 1<<len(positions)
        saved = {}
        def visit(k):
            if k in saved:
                return saved[k]
            i,l,r = self.nodes[k]
            if k<2 or i>max(positions):
                return (k,)*n
            a,b = visit(l),visit(r)
            if i in pos:
                out = tuple(b[j] if pos[i]&j else a[j] for j in range(n))
            else:
                out = tuple(self.make(i,x,y) for x,y in zip(a,b))
            saved[k] = out
            return out
        return visit(u)

    @lru_cache(None)
    def size(self,u):
        if u<2:
            return Fraction(u)
        i,a,b = self.nodes[u]
        return (self.size(a)+self.size(b))/2

    def unequal(self,u,x,y,n):
        h = self.sections(u,(x,y))
        z = (self.size(h[1])+self.size(h[2]))*(1<<(n-2))
        assert z.denominator==1
        return int(z)

    def offer(self,u,x,y):
        a,b,c,d = self.sections(u,(x,y))
        return self.op(a,d,True)!=1 or self.op(b,c,True)!=1

    def exchange(self,u,x,y,n):
        a,b,c,d = self.sections(u,(x,y))
        z = (self.size(b)+self.size(c)-2*self.size(self.op(b,c)))*(1<<(n-2))
        assert z.denominator==1
        return int(z)

    def clear(self):
        self.size.cache_clear()
        self.op.cache_clear()
        self.forget.cache_clear()


def replay(tape, pilot=False):
    diagram = Diagram()
    g = [tuple(range(1,9))]
    u = diagram.law(g[0])
    laws = []
    for step,(x,y) in enumerate(tape):
        valid = set().union(*g)
        assert x in valid and y in valid and x!=y
        assert diagram.offer(u,x,y)
        fresh = tuple(range(9+step*6,15+step*6))
        g = [tuple(z for z in a if z not in (x,y)) for a in g]+[fresh]
        u = diagram.pay(u,x,y,fresh)
        assert u>1
        laws.append(int(diagram.size(u)*(1<<(12+4*step))))
    names = sorted(set().union(*g))
    n = len(names)
    h = Counter()
    D = Fraction()
    table,extra,offers = {},{},{}
    for i,a in enumerate(g):
        for j,b in enumerate(g[i:],i):
            if not a or not b or (i==j and len(a)<2):
                continue
            x,y = a[0],b[int(i==j)]
            value = diagram.unequal(u,x,y,n)
            eligible = diagram.offer(u,x,y)
            lost = diagram.exchange(u,x,y,n)
            for l in a:
                for r in b:
                    if l!=r:
                        table[l,r]=table[r,l]=value
                        offers[l,r]=offers[r,l]=eligible
                        extra[l,r]=extra[r,l]=lost
    assert len(table)==n*(n-1)
    costs = {x:sum(offers[x,y] for y in names if y!=x) for x in names}
    num = 0
    for i,a in enumerate(g):
        for j,b in enumerate(g[i:],i):
            if not a or not b or (i==j and len(a)<2):
                continue
            x,y = a[0],b[int(i==j)]
            if not offers[x,y]:
                continue
            assert costs[x]==costs[y]
            fresh = tuple(range(9+len(tape)*6,15+len(tape)*6))
            v = diagram.pay(u,x,y,fresh)
            size = 6
            for c in g:
                rem = [z for z in c if z not in (x,y)]
                if rem and diagram.offer(v,rem[0],fresh[0]):
                    size+=len(rem)
            ways = comb(len(a),2) if i==j else len(a)*len(b)
            price = Fraction(2*ways,n*costs[x])
            h[size]+=price
            D+=price*Fraction(30,(n+4)*(size-1))
            num+=1
            if pilot and num==2:
                break
        if pilot and num==2:
            break
    assert pilot or sum(h.values())==1
    ans=dict(prefix_allowed= laws, named_offers=sum(offers.values())//2, classes_tested=num,
             prices={k:str(v) for k,v in sorted(h.items())},D=str(D),
             disagreement_rows=sorted((v,m//2) for v,m in Counter(table.values()).items()),
             maximum_exchange_loss=max(extra.values()))
    diagram.clear()
    return ans,table,offers,extra


def controlled(tape,f):
    result,c,o,d = replay(tape)
    keys = [k for k in c if k[0]<k[1]]
    def rename(k):
        return tuple(f.get(a,a) for a in k)
    assert all(c[k]==c[rename(k)] for k in keys)
    result['offer_difference'] = next(([k,rename(k),o[k],o[rename(k)]] for k in keys
                                        if o[k]!=o[rename(k)]),None)
    result['exchange_difference'] = next(([k,rename(k),d[k],d[rename(k)]] for k in keys
                                           if d[k]!=d[rename(k)]),None)
    return result


def swap(a,b):
    return {x:y for i in range(6) for x,y in [(a+i,b+i),(b+i,a+i)]}


if __name__=='__main__':
    left = [(1,2),(3,4),(9,15),(21,22),(23,24),(27,28),(29,33),(45,46),(47,51)]
    right = [(1,2),(3,4),(5,9),(10,21),(27,28),(29,30),(33,39),(45,46),(47,51)]
    if '--pilot' in sys.argv:
        print(replay(left,True)[0]['classes_tested'])
        raise SystemExit
    out = {}
    for k,H in [('seed',by_weight(8,[2,4,6])),('negative',by_weight(8,[2,3]))]:
        out[k] = verdict(8,H)
        assert out[k]['is_knot'] == (k=='seed')
    triple = [(1,2),(3,4),(9,10)]
    five = [(1,2),(3,4),(5,6),(7,9),(15,21)]
    out['three'] = controlled(triple,swap(15,21))
    out['three_after'] = [replay(triple+[p])[0] for p in [(5,15),(5,21)]]
    out['five'] = controlled(five,swap(27,33))
    assert out['five']['offer_difference']
    order = [1,5,6,4,0,3,2,7,8,9]
    def surviving(t):
        spent = set().union(*t)
        return [sorted(set(r)-spent) for r in [range(1,9)]+[range(i,i+6) for i in range(9,63,6)]]
    g,h = surviving(left),surviving(right)
    f = {x:y for i,j in enumerate(order) for x,y in zip(g[i],h[j],strict=True)}
    assert len(f)==len(set(f.values()))==44
    a,c,o,d = replay(left)
    b,r,t,e = replay(right)
    assert all(c[x,y]==r[f[x],f[y]] and o[x,y] and t[f[x],f[y]] for x,y in c)
    assert a['D']!=b['D'] and a['prefix_allowed'][-1]==b['prefix_allowed'][-1]
    assert all((d[x,y]==0) == (e[f[x],f[y]]==0) for x,y in d)
    out['nine'] = dict(left=a,right=b, matching=f,all_entries=len(c)//2,
           zero_exchange_flags_match=True, zero_exchange_pairs=sum(v==0 for v in d.values())//2,
           exchange_example=next(((x,y,d[x,y],e[f[x],f[y]]) for x,y in c if d[x,y]!=e[f[x],f[y]])))
    print(json.dumps(out,indent=2))

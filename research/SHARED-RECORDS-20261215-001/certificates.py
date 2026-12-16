"""Small controls from full projected words and direct tests of the initial partitions."""
from itertools import product, combinations, permutations
from collections import Counter
from fractions import Fraction as Q
from math import prod,comb
from pathlib import Path
import json,sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from sections import check
from parts import law


def partitions(n):
    if not n:
        yield ()
        return
    for p in partitions(n-1):
        yield p+((n,),)
        for j in range(len(p)):
            yield p[:j]+(p[j]+(n,),)+p[j+1:]


def records(n,H,J):
    price=Counter()
    examples={}
    for p in partitions(n):
        if len(p)==n:
            continue
        sums={}
        for w in product('01',repeat=n):
            t=tuple(sum(int(w[j-1]) for j in block)%2 for block in p)
            sums.setdefault(t,set()).add(''.join(w))
        ok=[[t for t,s in sums.items() if s<=r] for r in [H,J]]
        for locked in product(*([(False,True) if len(b)%2==0 else [False] for b in p])):
            price['tested']+=1
            tuples=[[t for t in raw if not any(x and y for x,y in zip(t,locked))] for raw in ok]
            if not all(tuples):
                continue
            stable=[]
            for raw in tuples:
                close=any(sum(i!=j for i,j in zip(a,b))==2 for a,b in combinations(raw,2))
                wait=any(len(b)==2 and not locked[i] and not t[i] for i,b in enumerate(p) for t in raw)
                stable.append(not (close or wait))
            for name,yes in zip(['forward','reverse','overlap'],stable+[all(stable)]):
                if yes:
                    price[name]+=1
                    examples.setdefault(name,dict(groups=p,locked=locked,tuples=tuples))
    return dict(totals=price,examples=examples)


def table(missing,n):
    def rec(i,words):
        if not words:
            return 0
        if not i:
            return 1
        return law.node(i,*[rec(i-1,[x for x in words if x[i-1]==b]) for b in '01'])
    return rec(n,missing)


def replay(n,h,path):
    out=[]
    def origin(i):
        return -i if i<=n else 1+(i-n-1)//6
    for j,(x,y) in enumerate(path):
        m,d,a,t=law.menu(h)
        assert x in d and y in d
        legal=bool(m[x]>>y&1)
        s,r=([i for i in d if origin(i)==origin(v)] for v in [x,y])
        slots=comb(len(s),2) if s==r else len(s)*len(r)
        assert all(bool(m[i]>>k&1)==legal for i in s for k in r if i!=k)
        pr=(Q(1,d[x])+Q(1,d[y]))/a if legal else Q(0)
        h=law.pay(h,x,y,n+1+j*6)
        assert legal==bool(h)
        out.append(dict(pair=[x,y],eligible=a,offers=t,degrees=[d[x],d[y]],
                        named=str(pr),record=str(pr*slots)))
        if not h:
            break
    return dict(steps=out,**{kind:str(prod(Q(r[kind]) for r in out)) for kind in ['record','named']})


def pairs(*words):
    return {''.join(w) for w in product('01',repeat=2*len(words[0]))
            if ''.join(str(int(a!=b)) for a,b in zip(w[::2],w[1::2])) in words}


def cases(pilot):
    h={'00'+x for x in ['0000','1111']}|{'11'+x for x in ['0000','1111']}
    h.update(c+''.join(w) for c,n in [('01',1),('10',3)] for w in product('01',repeat=4) if w.count('1')==n)
    j=h-{'001111','111111'}
    tests={'two':(pairs('11'),pairs('01'))}
    if not pilot:
        tests['three']=(pairs('110','001'),pairs('100','011'))
        tests['inactive']=h,j
        tests['whole']=tuple({format(i,'04b') for i in range(16) if i.bit_count()%2==b} for b in range(2))
        tests['odd_mixed']=tests['whole'][1],tests['whole'][0]-{'0000','1111'}
    ans={}
    for case,(H,J) in tests.items():
        n=len(next(iter(H)))
        z=records(n,H,J)
        value=z['totals']
        z['inputs']=[]
        for W in [H,J]:
            h=table(W,n)
            v=check(n,W)
            assert v['is_knot']
            d=dict(names=n,missing=sorted(W),canonical=v,eligible=law.menu(h)[2],offers=law.menu(h)[3])
            if case=='inactive':
                k=law.pay(h,1,2,7)
                d['degrees_after']=law.menu(k)[1]
                d['change']=replay(n,h,[(1,2)])
            if case in ['two','three']:
                d['lock']={}
                for first in range(1,n+1,2):
                    f=n+1
                    d['lock'][str(first)]=replay(n,h,[(first,first+1),(f,f+1),(f+2,f+3),(f+4,f+6),(f+5,f+12)])
            z['inputs'].append(d)
        z['matching']=next((perm for perm in permutations(range(n))
                 if {''.join(w[i] for i in perm) for w in J}==H),None)
        ans[case]=z
    return ans


if __name__=='__main__':
    print(json.dumps(cases('--pilot' in sys.argv),sort_keys=True,indent=1))
